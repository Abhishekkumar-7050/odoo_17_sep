/** @odoo-module **/

import { DateTimeField, dateField } from "@web/views/fields/datetime/datetime_field";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";
import { deserializeDate, deserializeDateTime } from "@web/core/l10n/dates";

export class DateRangeRestrictor extends DateTimeField {
    static defaultProps = {
        ...DateTimeField.defaultProps,
        showTime: false, // Set to true if you want to include time in the picker
        showSeconds: false,
    };

    getPickerProps() {
        const pickerProps = super.getPickerProps();
        const minDate = this.parseLimitDate(this.props.options.min_date);

        if (minDate) {
            pickerProps.minDate = minDate;
        }

        return pickerProps;
    }

    parseLimitDate(value) {
        if (value === "today") {
            return value;
        }
        if (value && this.props.record.data[value]) {
            const fieldValue = this.props.record.data[value];
            if (typeof fieldValue === "string") {
                // Handle Datetime field format
                return deserializeDateTime(fieldValue);
            }
            return fieldValue;
        }
        try {
            return this.field.type === "date" ? deserializeDate(value) : deserializeDateTime(value);
        } catch {
            return null;
        }
    }
}

export const customDateField = {
    ...dateField,
    component: DateRangeRestrictor,
    displayName: _t("Date Picker with Range"),
    supportedTypes: ["date", "datetime"], // Add support for datetime
    extractProps: ({ attrs, options }, dynamicInfo) => ({
        ...dateField.extractProps({ attrs, options }, dynamicInfo),
    }),
    fieldDependencies: ({ options, record }) => {
        const deps = [];
        const fieldNames = [
            options.min_date,
            "date_order",
        ].filter(Boolean);
        for (const fieldName of fieldNames) {
            if (record?.fields[fieldName] && !deps.some(dep => dep.name === fieldName)) {
                deps.push({
                    name: fieldName,
                    type: record.fields[fieldName].type,
                    readonly: false,
                });
            }
        }
        return deps;
    },
};

registry.category("fields").add("date_range_restrictor", customDateField);