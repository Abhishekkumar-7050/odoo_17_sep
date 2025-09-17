# import xmlrpc.client
# import pandas as pd
# import socket

# # --- Odoo Connection Details ---
# # Make sure these details are correct for your Odoo instance
# ODOO_URL = 'http://localhost:8015'
# DB_NAME = 'spring_5_aug'
# USERNAME = 'leroymiller@sprigs.life'
# PASSWORD = '123'

# # --- File Path ---
# # The path to your Excel file
# XLSX_FILE_PATH = 'Inventory_product.xlsx'

# # --- Configuration ---
# # Set a global timeout for all network requests to prevent indefinite hanging
# REQUEST_TIMEOUT = 60 # seconds

# def create_locations():
#     """
#     Reads the 'Bin' column from an Excel file and creates the full
#     hierarchical stock locations in Odoo.
#     """
#     # Set the global socket timeout
#     socket.setdefaulttimeout(REQUEST_TIMEOUT)
#     print(f"🚀 Starting location creation process...")

#     try:
#         # 1. Connect and Authenticate to Odoo
#         print(f"Connecting to Odoo at {ODOO_URL}...")
#         common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
#         uid = common.authenticate(DB_NAME, USERNAME, PASSWORD, {})
        
#         if not uid:
#             print("❌ Authentication failed. Please check your credentials and ensure Odoo is running.")
#             return

#         models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
#         print(f"✅ Connection successful. Logged in with User ID: {uid}")

#         # Helper function to make Odoo API calls cleaner
#         def execute(model, method, *args, **kwargs):
#             return models.execute_kw(DB_NAME, uid, PASSWORD, model, method, args, kwargs)

#         # 2. Read the Excel File and get unique bin locations
#         print(f"Reading data from '{XLSX_FILE_PATH}'...")
#         df = pd.read_excel(XLSX_FILE_PATH).fillna('')
#         unique_bins = df['Bin'].unique()
#         print(f"Found {len(unique_bins)} unique bin locations to process.")

#         # 3. Loop through each unique bin and create the hierarchy
#         print("\n--- Starting Location Creation ---")
#         for bin_location_name in unique_bins:
#             bin_location_name = str(bin_location_name).strip()
#             if not bin_location_name:
#                 continue

#             print(f"\nProcessing Bin Location: '{bin_location_name}'...")
            
#             parts = bin_location_name.split('-')
#             current_parent_location_id = False
#             current_path = ""

#             for i, part in enumerate(parts):
#                 if i == 0:
#                     current_path = part
#                 else:
#                     current_path = f"{current_path}{part}"
                
#                 print(f"      -> Processing path part: '{current_path}'")
                
#                 location_ids = execute('stock.location', 'search', [('complete_name', '=', current_path)])
                
#                 if location_ids:
#                     current_parent_location_id = location_ids[0]
#                     print(f"         -> Found existing location (ID: {current_parent_location_id}).")
#                 else:
#                     print(f"         -> Location not found. Creating it...")
#                     new_loc_vals = {
#                         'name': part,
#                         'location_id': current_parent_location_id,
#                     }
#                     create_result = execute('stock.location', 'create', new_loc_vals)
                    
#                     if isinstance(create_result, list):
#                         new_loc_id = create_result[0] if create_result else None
#                     else:
#                         new_loc_id = create_result
                    
#                     if new_loc_id:
#                         current_parent_location_id = new_loc_id
#                         print(f"         -> ✅ Created new location (ID: {current_parent_location_id}).")
#                     else:
#                         print(f"         -> ❌ FAILED to create new location part.")
#                         break

#     except Exception as e:
#         print(f"\nAn unexpected error occurred: {e}")
#     finally:
#         print("\n--- Location creation finished. ---")

# if __name__ == "__main__":
#     create_locations()


# import xmlrpc.client
# import pandas as pd
# import socket

# # --- Odoo credentials ---
# ODOO_URL = 'http://localhost:8015'
# DB_NAME = 'spring_5_aug'
# USERNAME = 'leroymiller@sprigs.life'
# PASSWORD = '123'

# # --- Excel file path ---
# XLSX_FILE_PATH = 'Inventory_product.xlsx'

# # --- Network timeout configuration ---
# REQUEST_TIMEOUT = 60  # seconds

# def create_locations():
#     socket.setdefaulttimeout(REQUEST_TIMEOUT)
#     print("🚀 Starting location creation process...")

#     try:
#         common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
#         uid = common.authenticate(DB_NAME, USERNAME, PASSWORD, {})
#         if not uid:
#             print("❌ Authentication failed!")
#             return

#         models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
#         print(f"✅ Connected. UID: {uid}")

#         def execute(model, method, *args, **kwargs):
#             return models.execute_kw(DB_NAME, uid, PASSWORD, model, method, args, kwargs)

#         # 1) Fetch Warehouse → get its view-type node:
#         import pdb; pdb.set_trace()
#         search_domain = [
#             ('usage', '=', 'view'),
#             ('name', '=', 'WH')  
#         ]
#         view_loc_ids = execute('stock.location', 'search', search_domain,)

        
#         if not view_loc_ids:
#             print("❌ No warehouse view found. Create a warehouse first.")
#             return
#         view_loc_id = view_loc_ids[0]
#         print(f"Warehouse view-location ID: {view_loc_id}")

#         # 2) Read unique 'Bin' strings from Excel:
#         df = pd.read_excel(XLSX_FILE_PATH).fillna('')
#         unique_bins = df['Bin'].unique()
#         print(f"Found {len(unique_bins)} bins to process.")

#         print("\n--- Creating Locations Under Warehouse View ---")
#         for bin_name in unique_bins:
#             bin_name = str(bin_name).strip()
#             if not bin_name:
#                 continue
#             print(f"\nProcessing: '{bin_name}'")
#             parts = bin_name.split('-')
#             parent_id = view_loc_id

#             for part in parts:
#                 part = part.strip()
#                 # Search under current parent:
#                 loc_ids = execute('stock.location', 'search', [('name', '=', part), ('location_id', '=', parent_id)])
#                 if loc_ids:
#                     parent_id = loc_ids[0]
#                     print(f"  → Found existing '{part}' (ID: {parent_id})")
#                 else:
#                     print(f"  → Creating new internal location '{part}'")
#                     new_id = execute('stock.location', 'create', [{
#                         'name': part,
#                         'location_id': parent_id,
#                         'usage': 'internal'
#                     }])
#                     # new_id is returned as a list, so grab the first element
#                     if isinstance(new_id, list):
#                         parent_id = new_id[0]
#                     else:
#                         parent_id = new_id
#                     print(f"     Created '{part}' (ID: {parent_id})")

#         print("\n--- Location creation completed! ---")

#     except Exception as e:
#         print(f"\nError occurred: {e}")


# if __name__ == "__main__":
#     create_locations()


# import xmlrpc.client
# import pandas as pd
# import socket

# # --- Odoo Connection ---
# ODOO_URL = 'http://localhost:8015'
# DB_NAME = 'spring_5_aug'
# USERNAME = 'leroymiller@sprigs.life'
# PASSWORD = '123'

# # --- Excel file path ---
# XLSX_PATH = 'Inventory_product.xlsx'

# # --- Network timeout ---
# REQUEST_TIMEOUT = 60  # seconds

# def create_locations():
#     socket.setdefaulttimeout(REQUEST_TIMEOUT)
#     common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
#     uid = common.authenticate(DB_NAME, USERNAME, PASSWORD, {})
#     if not uid:
#         print("❌ Authentication failed!")
#         return
#     models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
#     print(f"✅ Connected as UID {uid}")

#     def execute(model, method, *args, **kwargs):
#         return models.execute_kw(DB_NAME, uid, PASSWORD, model, method, args, kwargs or {})

#     df = pd.read_excel(XLSX_PATH).fillna('')
#     bins = df['Bin'].unique()
#     print(f"Found {len(bins)} unique bin paths.")

#     for bin_path in bins:
#         path = str(bin_path).strip()
#         if not path:
#             continue
#         print(f"\nProcessing path: '{path}'")
#         parts = path.split('-')
#         parent_id = False
#         import pdb; pdb.set_trace()
#         for i, part in enumerate(parts):
#             part = part.strip()
#             # Handle warehouse code at first part
#             if i == 0:
#                 wh_ids = execute('stock.warehouse', 'search', [('code', '=', part)])
#                 if wh_ids:
                    
#                     parent_id =  wh_ids[0]
#                     print(f"  → Found warehouse '{part}', using stock location ID {parent_id}")
#                 else:
#                     print(f"  → Warehouse '{part}' not found. Creating new warehouse '{part}'")
#                     wh_id = execute('stock.warehouse', 'create', [{
#                         'name': part,
#                         'code': part
#                     }])
#                     wh_data_new = execute(
#                     'stock.warehouse',
#                     'search',
#                     [('id', '=', wh_id)],
                
#                 )
#                     if wh_data_new:
#                         parent_id = wh_data_new[0]
#                         print(f"     Created warehouse '{part}', stock location ID: {parent_id}")
#                         continue

#             # Create or find internal location under warehouse stock location
#             usage = 'internal'
#             domain = [('name', '=', part), ('location_id', '=', parent_id)]
#             loc_ids = execute('stock.location', 'search', domain)
#             if loc_ids:
#                 parent_id = loc_ids[0]
#                 print(f"  → Found location '{part}' under parent {parent_id}")
#             else:
#                 print(f"  → Creating location '{part}' under parent {parent_id}")
#                 new_id = execute('stock.location', 'create', [{
#                     'name': part,
#                     'location_id': parent_id,
#                     'usage': usage
#                 }])
#                 parent_id = new_id if isinstance(new_id, int) else new_id[0]
#                 print(f"     Created '{part}' (ID: {parent_id})")

#     print("\n✅ All locations (and warehouses, where needed) created successfully.")

# if __name__ == '__main__':
#     create_locations()


import xmlrpc.client
import pandas as pd
import socket

# --- Odoo Connection ---
ODOO_URL = 'http://localhost:8015'
DB_NAME = 'spring_5_aug'
USERNAME = 'leroymiller@sprigs.life'
PASSWORD = '123'

# --- Excel file path ---
XLSX_PATH = 'Inventory_product.xlsx'

# --- Network timeout ---
REQUEST_TIMEOUT = 60  # seconds

def create_locations():
    socket.setdefaulttimeout(REQUEST_TIMEOUT)
    common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
    uid = common.authenticate(DB_NAME, USERNAME, PASSWORD, {})
    if not uid:
        print("❌ Authentication failed!")
        return

    models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
    print(f"✅ Connected as UID {uid}")

    def execute(model, method, args=None, kwargs=None):
        return models.execute_kw(DB_NAME, uid, PASSWORD, model, method, args or [], kwargs or {})

    df = pd.read_excel(XLSX_PATH).fillna('')
    bins = df['Bin'].unique()
    print(f"Found {len(bins)} unique bin paths.")

    for bin_path in bins:
        path = str(bin_path).strip()
        if not path:
            continue
        print(f"\nProcessing path: '{path}'")
        parts = path.split('-')
        parent_id = False


        import pdb; pdb.set_trace()
        for i, part in enumerate(parts):
            part = part.strip()

            if i == 0:
                # Look up warehouse and get its view-type node (root location)
                wh_data = execute(
                    'stock.warehouse', 'search_read',
                    args=[[('code', '=', part)]],
                    kwargs={'fields': ['view_location_id', 'lot_stock_id'], 'limit': 1}
                )
                if wh_data:
                    parent_id = wh_data[0]['view_location_id'][0]
                    print(f"  → Using warehouse view node for '{part}', location ID: {parent_id}")
                else:
                    print(f"  → Warehouse '{part}' not found. Creating...")
                    wh_id = execute('stock.warehouse', 'create',
                                    args=[{'name': part, 'code': part}])
                    wh_new = execute(
                        'stock.warehouse', 'search_read',
                        args=[[('id', '=', wh_id)]],
                        kwargs={'fields': ['view_location_id'], 'limit': 1}
                    )
                    parent_id = wh_new[0]['view_location_id'][0]
                    print(f"     Created warehouse '{part}', view location ID: {parent_id}")
                continue

            # Create or reuse internal location under the view node
            domain = [('name', '=', part), ('location_id', '=', parent_id)]
            loc_ids = execute('stock.location', 'search', args=[domain])
            if loc_ids:
                parent_id = loc_ids[0]
                print(f"  → Found location '{part}' under parent {parent_id}")
            else:
                print(f"  → Creating location '{part}' under parent {parent_id}")
                new_id = execute('stock.location', 'create', args=[{
                    'name': part,
                    'location_id': parent_id,
                    'usage': 'internal',
                }])
                parent_id = new_id[0] if isinstance(new_id, list) else new_id
                print(f"     Created '{part}' (ID: {parent_id})")

    print("\n✅ All locations created (bypassing the “Stock” level).")

if __name__ == '__main__':
    create_locations()
