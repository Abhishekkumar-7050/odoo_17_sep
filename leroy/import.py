
import xmlrpc.client
import pandas as pd
import socket


# --- Odoo Connection Details ---
# Make sure these details are correct for your Odoo instance
ODOO_URL = 'http://localhost:8015'
DB_NAME = 'spring_5_aug'
USERNAME = 'leroymiller@sprigs.life'
PASSWORD = '123'

# --- File Path ---
# The path to your Excel file
XLSX_FILE_PATH = 'Inventory_product.xlsx'

# --- Configuration ---
# The default stock location in Odoo. Change if yours is different.
STOCK_LOCATION_NAME = 'WH/Stock'
# Set a global timeout for all network requests to prevent indefinite hanging
REQUEST_TIMEOUT = 60 # seconds

def create_or_update_products():
    """
    Connects to Odoo to find products by SKU and updates them. 
    If a product is not found, it creates a new one using data from the Excel sheet.
    """
    # Set the global socket timeout
    socket.setdefaulttimeout(REQUEST_TIMEOUT)
    print(f"🚀 Starting 'Create or Update' product process (Timeout set to {REQUEST_TIMEOUT}s)...")

    try:
        # 1. Connect and Authenticate to Odoo
        print(f"Connecting to Odoo at {ODOO_URL}...")
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(DB_NAME, USERNAME, PASSWORD, {})
        
        if not uid:
            print("Authentication failed. Please check your credentials and ensure Odoo is running.")
            return

        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        print(f" Connection successful. Logged in with User ID: {uid}")

        # Helper function to make Odoo API calls cleaner
        def execute(model, method, *args, **kwargs):
            return models.execute_kw(DB_NAME, uid, PASSWORD, model, method, args, kwargs)

        # 2. Read the Excel File into a pandas DataFrame
        print(f"Reading data from '{XLSX_FILE_PATH}'...")
        # fillna('') ensures that any empty cells are treated as empty strings, not 'NaN'
        df = pd.read_excel(XLSX_FILE_PATH).fillna('') 
        print(f"Found {len(df)} rows to process.")

        # 3. Get the internal ID of the main stock location

        main_location_ids = execute('stock.location', 'search', [('complete_name', '=', STOCK_LOCATION_NAME)])
        if not main_location_ids:
            print(f" Error: Main stock location '{STOCK_LOCATION_NAME}' not found in Odoo.")
            return
        main_stock_location_id = main_location_ids[0]

        # 4. Loop through each row in the DataFrame to process each product
        print("\n--- Starting Product Processing ---")
        for index, row in df.iterrows():
            product_sku = str(row.get('SKU', '')).strip()

            # Skip rows where the SKU is missing
            if not product_sku:
                print(f"Skipping row {index + 2}: SKU is empty.")
                continue

            print(f"\nProcessing row {index + 2} for SKU: '{product_sku}'...")
            product_id = None
            # Search for an existing product with the same SKU
            product_ids = execute('product.product', 'search', [('default_code', '=', product_sku)], limit=1)

            # --- Main Create or Update Logic ---
            if product_ids:
                # --- PRODUCT FOUND: UPDATE IT ---
                product_id = product_ids[0]
                print(f"   -> Found existing product (ID: {product_id}). Preparing to update.")

                vals_to_update = {}
                new_barcode = str(row.get('Barcode', '')).strip()
                if new_barcode:
                    vals_to_update['barcode'] = new_barcode
                
                new_name = str(row.get('Product', '')).strip()
                if new_name:
                    vals_to_update['name'] = new_name

                if vals_to_update:
                    execute('product.product', 'write', [product_id], vals_to_update)
                    print(f"   -> Wrote general data: {vals_to_update}")

            else:
                # --- PRODUCT NOT FOUND: CREATE IT (IN MULTIPLE STEPS FOR SAFETY) ---
                print(f"   -> Product not found. Preparing to create.")
                
                product_name = str(row.get('Product', '')).strip()
                if not product_name:
                    print(f"   ->  Skipping creation: 'Product' name column is empty.")
                    continue
                
                # Step A: Create the product with the correct type from the start.
                # 'product' is the internal name for 'Storable Product'.
                try:
                    new_product_data = {
                        'name': product_name, 
                        'is_storable': True
                    }
                    new_product_id_list = execute('product.product', 'create', [new_product_data])
                    if new_product_id_list:
                        product_id = new_product_id_list[0]
                        print(f"   ->  Step 1/2: Created basic product with ID: {product_id}")
                    else:
                        print("   ->  FAILED to create product, Odoo did not return an ID.")
                        continue
                except xmlrpc.client.Fault as e:
                    print(f"   ->  FAILED to create product. Error: {e.faultString}")
                    continue 

                # Step B: Now, update the new product with the SKU and other fields.
                vals_to_write = {
                    'default_code': product_sku,
                }
                new_barcode = str(row.get('Barcode', '')).strip()
                if new_barcode:
                    vals_to_write['barcode'] = new_barcode
                
                try:
                    print(f"   -> Attempting to update new product with extra data: {vals_to_write}")
                    execute('product.product', 'write', [product_id], vals_to_write)
                    print(f"   ->  Step 2/2: Updated new product successfully.")
                except xmlrpc.client.Fault as e:
                    print(f"   ->  FAILED to update the newly created product with SKU/Barcode. Error: {e.faultString}")
                    continue

            # --- UPDATE QUANTITY for both newly created and existing products ---

            import pdb; pdb.set_trace()
            if product_id:
                new_qty_value = row.get('Quantity on hand')
                if pd.notna(new_qty_value) and new_qty_value != '':
                    try:
                        quantity_to_set = float(new_qty_value)
                        bin_location_name = str(row.get('Bin', '')).strip()
                        
                        target_location_id = None

                        if bin_location_name:
                            print(f"   -> Handling Bin Location: '{bin_location_name}'")

                            # Replace '-' with '/' to match DB storage format
                            normalized_location_name = bin_location_name.replace("-", "/")

                            # Search for the specific bin location
                            bin_location_ids = execute(
                                'stock.location',
                                'search',
                                [('complete_name', '=', normalized_location_name)]
    )
                            if bin_location_ids:
                                target_location_id = bin_location_ids[0]
                                print(f"      -> Found existing bin location (ID: {target_location_id}).")
                            else:
                                # If not found, create it as a child of the main stock location
                                print(f"      -> Bin location not found. Creating it...")
                                new_loc_vals = {
                                    'name': bin_location_name,
                                    'location_id': main_stock_location_id,
                                    
                                }
                                # Handle both integer and list return types from the 'create' method
                                create_result = execute('stock.location', 'create', new_loc_vals)
                                if isinstance(create_result, list):
                                    target_location_id = create_result[0] if create_result else None
                                else:
                                    target_location_id = create_result # Assume it's an integer

                                if target_location_id:
                                    print(f"      ->  Created new bin location (ID: {target_location_id}).")
                                else:
                                    print("      ->  FAILED to create new bin location.")
                        else:
                            # If no bin is specified, use the main stock location
                            target_location_id = main_stock_location_id
                            print("   -> No Bin specified, using main stock location.")

                        if target_location_id:
                            print(f"   -> Attempting to set quantity to {quantity_to_set} in location ID {target_location_id}...")
                            
                            # Step A: Find the specific quant for our product and location.
                            quant_ids = execute(
                                'stock.quant', 'search',
                                [('product_id', '=', product_id), ('location_id', '=', target_location_id)]
                            )
                            
                            quant_id = None
                            if quant_ids:
                                # If a quant exists, update its counted quantity.
                                quant_id = quant_ids[0]
                                vals =  {'inventory_quantity': quantity_to_set,}
                                values = execute('stock.quant', 'write', [quant_id],vals)
                                print(f"      -> Found and updated existing stock quant (ID: {quant_id}). , {values}")
                            else:
                                # If no quant exists, create a new one with the counted quantity.
                                quant_vals = {
                                    'product_id': product_id,
                                    'location_id': target_location_id,
                                    'inventory_quantity': quantity_to_set,
                                }
                                # Handle both integer and list return types from the 'create' method
                                create_result = execute('stock.quant', 'create', quant_vals)
                                if isinstance(create_result, list):
                                    quant_id = create_result[0] if create_result else None
                                else:
                                    quant_id = create_result # Assume it's an integer
                                
                                if quant_id:
                                    print(f"      -> Created new stock quant (ID: {quant_id}).")
                                else:
                                    print("      ->  FAILED to create a new stock quant.")
                                    continue

                            # Step B: Apply the inventory change for the quant. This is the crucial step.
                            if quant_id:
                                # **THIS IS THE FIX**: Calling action_apply_inventory without the extra context
                                # which can sometimes cause issues in custom environments.
                                execute('stock.quant', 'action_apply_inventory', [quant_id])
                                print(f"   ->  Set 'Quantity on hand' successfully via direct stock.quant manipulation.")
                            
                    except ValueError:
                        print(f"   ->  Skipping quantity update: Value '{new_qty_value}' is not a valid number.")
                    except xmlrpc.client.Fault as e:
                        print(f"   ->  FAILED to update quantity. Error: {e.faultString}")
                else:
                    print("   -> Skipping quantity update: 'Quantity on hand' is empty.")

    except Exception as e:
        print(f"\nAn unexpected error occurred: {e}")
    finally:
        print("\n--- Product processing finished. ---")


# This ensures the script runs when you execute it from the command line
if __name__ == "__main__":
    create_or_update_products()


