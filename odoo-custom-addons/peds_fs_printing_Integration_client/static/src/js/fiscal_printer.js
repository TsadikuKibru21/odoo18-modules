/** @odoo-module **/
import { FormController } from "@web/views/form/form_controller";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";

const FormControllerPatch = {
  setup() {
    this._super();
    this.rpc = useService("rpc");
    this.notification = useService("notification");
    this.loadFiscalPrinterSettings();
  },
  async loadFiscalPrinterSettings() {
    try {
      const settings = await this.rpc("/fiscal_printer/get_config");
      this.fiscalPrinterSettings = {
          apiKey: settings.api_key,
          machineId: settings.machine_id,
          hostAddress: settings.host_address,
      };
      console.log("[Fiscal Printer] Settings loaded", this.fiscalPrinterSettings);
    } catch (err) {
      const errorMessage = err.message || JSON.stringify(err);
      console.error("[Fiscal Printer] Failed to load settings", err);
      this.notification.add(
          `Failed to load fiscal printer settings. Error: ${errorMessage}`,
          { type: "danger" }
      );
  }
  
  },
  async printToPOS() {
    console.log("[Fiscal Printer] Print to POS clicked");
    const invoiceId = this.model.root.resId;
    this.loadFiscalPrinterSettings();
  
    if (this.model.root.data.fs_number && this.model.root.data.fs_number !== "N/A") {
      this.notification.add(`This invoice has already been printed to POS with FS Number: ${this.model.root.data.fs_number}`, {
        title: "Already Printed",
        type: "warning",
      });
      return;
    }
  
    const { apiKey, hostAddress } = this.fiscalPrinterSettings || {};
    if (!apiKey || !hostAddress) {
      this.notification.add("Fiscal printer configuration is missing. Please check settings.", { type: "danger" });
      return;
    }
  
    let payload;
    try {
      const data = await this.rpc("/fiscal_printer/get_invoice_data", { invoice_id: invoiceId });
      if (data.error) {
        this.notification.add(data.error, { type: "danger" });
        return;
      }
  
      payload = data.payload;
      const transactionId = payload.TransactionID;
      const url = `${hostAddress}/pedsfpsrv/api/SalesInvoice/PrintInvoice`;
      const headers = {
        "Content-Type": "application/json",
        ApiKey: apiKey,
      };
  
      const response = await fetch(url + "?printCopy=false", {
        method: "POST",
        headers,
        body: JSON.stringify(payload),
      });
  
      if (!response.ok) throw new Error(`POS machine responded with status: ${response.status}`);
  
      const result = await response.json();
      console.log("[Fiscal Printer] POS Response:", result);
  
      if (result.Success === "true") {
        await this.rpc("/fiscal_printer/update_fs_fields", {
          invoice_id: invoiceId,
          response_content: result.Content || {},
          transaction_id: transactionId,
        });
        const sequenceResult = await this.rpc("/fiscal_printer/increment_sequence");
        if (!sequenceResult.success) throw new Error("Failed to increment sequence");
  
        this.notification.add(result.ShortMessage || "Invoice printed to POS successfully!", {
          title: "POS Print Result",
          type: "success",
        });
      } else {
        await this.rpc("/fiscal_printer/set_transaction_id", {
          invoice_id: invoiceId,
          transaction_id: transactionId,
        });
        this.notification.add(result.ShortMessage || "Failed to print invoice to POS.", {
          title: "POS Print Result",
          type: "warning",
        });
      }
    } catch (error) {
      console.error("[Fiscal Printer] Print error:", error);
      this.notification.add(`Error communicating with POS: ${error.message}`, { type: "danger" });
      if (payload) {
        await this.rpc("/fiscal_printer/set_transaction_id", {
          invoice_id: invoiceId,
          transaction_id: payload.TransactionID,
        });
      }
    }
  }
  ,
  async cancelPOS() {
  console.log("[Fiscal Printer] Cancel POS clicked");
  const invoiceId = this.model.root.resId;

  const { apiKey,machineId, hostAddress, } = this.fiscalPrinterSettings || {};
  if (!apiKey || !hostAddress) {
    this.notification.add("Fiscal printer configuration is missing. Please check settings.", { type: "danger" });
    return;
  }

  try {

    const url = `${hostAddress}/pedsfpsrv/api/SalesInvoice/cancelfstransaction`;
    const headers = {
      ApiKey: apiKey,
    };

    const response = await fetch(url + `?fpMachineId=${machineId}`, {
      method: "GET",
      headers,
    });

    if (!response.ok) throw new Error(`POS machine responded with status: ${response.status}`);

    const result = await response.json();
    console.log("[Fiscal Printer] Cancel Response:", result);
    this.notification.add(result["Cancelation Result Message"] || "Fiscal transaction canceled successfully.", {
      title: "Cancellation Result",
      type: "info",
    });
  } catch (error) {
    console.error("[Fiscal Printer] Cancel error:", error);
    this.notification.add(`Error canceling fiscal transaction: ${error.message}`, { type: "danger" });
  }
  },
  async getFSInfo() {
  console.log("[Fiscal Printer] Get POS FS Info clicked");
  const invoiceId = this.model.root.resId;
  const transactionId = this.model.root.data.fs_transaction_id || this.model.root.data.name;

  const { apiKey, hostAddress } = this.fiscalPrinterSettings || {};
  if (!apiKey) {
    this.notification.add("Fiscal printer configuration Apikey is missing. Please check settings.", { type: "danger" });
    return;
  }
  if (!hostAddress) {
    this.notification.add("Fiscal printer configuration Host Address is missing. Please check settings.", { type: "danger" });
    return;
  }

  try {

    const url = `${hostAddress}/pedsfpsrv/api/SalesInvoice/getinvoiceprintstatus`;
    const headers = {
      "Content-Type": "application/json",
      ApiKey: apiKey,
    };
    const payload = {
      ThirdPartyID: "Odoo",
      TenantId: "DefaultTenant",
      TransactionID: transactionId,
    };
    console.log(url);
    const response = await fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(payload),
    });

    if (!response.ok) throw new Error(`POS machine responded with status: ${response.status}`);

    const result = await response.json();
    console.log("[Fiscal Printer] FS Info Response:", result);

    if (result.Success === "true") {
      await this.rpc("/fiscal_printer/update_fs_fields", {
        invoice_id: invoiceId,
        response_content: result.Content || {},
        transaction_id: transactionId,
      });

      const content = result.Content || {};
      const message = `FS Invoice Number: ${content.FSInvoiceNumber || "N/A"}\n` +
                      `Machine ID: ${content.FPMachineID || "N/A"}\n` +
                      `EJ Number: ${content.EJNumber || "N/A"}\n` +
                      `Timestamp: ${content.TimeStamp || "N/A"}`;

      this.notification.add(message, {
        title: "Fiscal Status Info",
        type: "info",
      });
    } else {
      this.notification.add(result.ShortMessage || "Invoice not found or not printed.", {
        title: "Fiscal Status Info",
        type: "warning",
      });
    }
  } catch (error) {
    console.error("[Fiscal Printer] Get FS Info error:", error);
    this.notification.add(`Error retrieving fiscal status: ${error.message}`, { type: "danger" });
  }
  },
  };

patch(FormController.prototype, "peds_fs_printing_Integration_client.POS", FormControllerPatch);

console.log("[Fiscal Printer] FormController patched");