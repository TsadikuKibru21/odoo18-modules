/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, useRef, onMounted, onWillUnmount, useState } from "@odoo/owl";
import { loadJS } from "@web/core/assets";
import { ChartRenderer } from "./chart_renderer";
import { user } from "@web/core/user";

const actionRegistry = registry.category("actions");

export class CombinedDashboard extends Component {
    static template = "combined_dashboard.combined_dashboard";
    static components = { ChartRenderer };

    setup() {
        // Initialize services
        console.log("##########  this ",this)
        this.orm = useService("orm");
        this.action = useService("action");
        // this.session = useService("session");
        this.notification = useService("notification");
        this.user=user
        console.log("##########  this ",this)
        // Global Filter State
        this.startDate = useState({ value: "" });
        this.endDate = useState({ value: "" });
        this.selectedCompanyId = useState({ value: null });
        this.companies = useState([]);
        this.error = useState({ value: null });

        // Sales State
        this.salesData = useState({
            labels: [],
            datasets: [{ data: [], label: "Top Orders", backgroundColor: [], borderColor: [], borderWidth: 1 }],
        });
        this.salesStats = useState({
            totalSales: 0,
            totalQuotations: 0,
            totalOrders: 0,
            totalRevenue: "0.00",
            salesPercent: 0,
            quotationsPercent: 0,
            ordersPercent: 0,
            revenuePercent: 0,
        });
        this.salesCanvasRef = useRef("salesCanvas");
        this.salesCanvasRefTwo = useRef("salesCanvasTwo");
        this.salesCanvasRefThree = useRef("salesCanvasThree");

        // Inventory State
        this.inventoryData = useState({
            labels: [],
            datasets: [{ data: [], label: "Product Stock", backgroundColor: [], borderColor: [], borderWidth: 1 }],
        });
        this.inventoryStats = useState({
            totalProducts: 0,
            totalStock: 0,
            totalStockValue: 0,
            stockMovements: 0,
        });
        this.inventoryCanvasRef = useRef("inventoryCanvas");
        this.inventoryCanvasRefTwo = useRef("inventoryCanvasTwo");
        this.inventoryCanvasRefThree = useRef("inventoryCanvasThree");

        // Purchase State
        this.purchaseData = useState({
            labels: [],
            datasets: [{ data: [], label: "Top Purchase Orders", backgroundColor: [], borderColor: [], borderWidth: 1 }],
        });
        this.purchaseStats = useState({
            totalPurchases: 0,
            totalRFQs: 0,
            totalOrders: 0,
            totalSpent: "0.00",
        });
        this.purchaseCanvasRef = useRef("purchaseCanvas");
        this.purchaseCanvasRefTwo = useRef("purchaseCanvasTwo");
        this.purchaseCanvasRefThree = useRef("purchaseCanvasThree");

        onWillStart(async () => {
            try {
                console.log("Loading Chart.js...");
                await loadJS("https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js");
                console.log("Chart.js loaded, version:", window.Chart?.version || "unknown");
            } catch (e) {
                console.error("Failed to load Chart.js:", e);
                this.error.value = "Failed to load Chart.js library.";
                this.notification.add(this.error.value, { title: "Error", type: "danger" });
            }
            await this.fetchCompanies();
        });

        onMounted(() => {
            this.fetchAllData();
        });

        onWillUnmount(() => {
            // Chart instances are destroyed in ChartRenderer
        });
    }

    // Fetch allowed companies
    async fetchCompanies() {
        try {
            const user = await this.orm.read("res.users", [this.user.userId], ["company_ids"]);
            if (!user) {
                throw new Error("No user ID available in session");
            }
            // const user = await this.orm.call("res.users", "read", [userId], ["company_ids"]);
            console.log("Fetched user data:", user);
            const companyIds = user[0]?.company_ids || [];
            this.companies = await this.orm.searchRead("res.company", [['id', 'in', companyIds]], ["id", "name"]);
            console.log("Fetched companies:", this.companies);
            if (this.companies.length > 0) {
                this.selectedCompanyId.value = this.companies[0].id;
            } else {
                throw new Error("No companies available for the current user");
            }
        } catch (e) {
            console.error("Failed to fetch companies:", e);
            this.error.value = "Failed to fetch companies: " + e.message;
            this.notification.add(this.error.value, { title: "Error", type: "danger" });
        }
    }

    // Fetch all data
    async fetchAllData() {
        if (!this.selectedCompanyId.value) {
            this.error.value = "No company selected, please select a company.";
            this.notification.add(this.error.value, { title: "Error", type: "danger" });
            return;
        }
        try {
            this.error.value = null;
            await Promise.all([
                this.fetchSalesData(),
                this.fetchSalesStats(),
                this.fetchInventoryData(),
                this.fetchInventoryStats(),
                this.fetchPurchaseData(),
                this.fetchPurchaseStats(),
            ]);
        } catch (e) {
            console.error("Failed to fetch dashboard data:", e);
            this.error.value = "Failed to fetch dashboard data: " + e.message;
            this.notification.add(this.error.value, { title: "Error", type: "danger" });
        }
    }

    // Sales Methods
    async fetchSalesData() {
        try {
            const domain = [['company_id', '=', this.selectedCompanyId.value]];
            if (this.startDate.value) domain.push(['date_order', '>=', this.startDate.value]);
            if (this.endDate.value) domain.push(['date_order', '<=', this.endDate.value]);
            const data = await this.orm.searchRead("sale.order.line", domain, ["product_id", "order_id", "price_total"]);
            console.log('Fetched sales data:', data);
            this.salesData.labels = data.map(item => item.order_id[1] || "Unknown Order");
            this.salesData.datasets[0].data = data.map(item => item.price_total || 0);
            this.salesData.datasets[0].label = "Top Orders";
            if (!data.length) {
                console.warn("No sales data found for the given filters");
            }
        } catch (e) {
            console.error("Failed to fetch sales data:", e);
            this.salesData.labels = [];
            this.salesData.datasets[0].data = [];
            throw new Error("Failed to fetch sales data: " + e.message);
        }
    }

    async fetchSalesStats() {
        try {
            const domain = [['company_id', '=', this.selectedCompanyId.value]];
            if (this.startDate.value) domain.push(['date_order', '>=', this.startDate.value]);
            if (this.endDate.value) domain.push(['date_order', '<=', this.endDate.value]);
            const [totalSales, totalQuotations, totalOrders, totalRevenue] = await Promise.all([
                this.orm.searchRead("sale.order", [...domain, ['state', '=', 'sale']], ["amount_total"]),
                this.orm.searchRead("sale.order", [...domain, ['state', 'in', ['draft', 'sent']]], ["amount_total"]),
                this.orm.searchRead("sale.order", [...domain, ['state', 'in', ['sale', 'draft', 'sent']]], ["amount_total"]),
                this.orm.searchRead("sale.order", [...domain, ['state', '=', 'sale']], ["amount_total"])
            ]);
            const totalSalesAmount = totalSales.reduce((sum, order) => sum + (order.amount_total || 0), 0);
            const totalQuotationsAmount = totalQuotations.reduce((sum, order) => sum + (order.amount_total || 0), 0);
            const totalOrdersAmount = totalOrders.reduce((sum, order) => sum + (order.amount_total || 0), 0);
            this.salesStats.totalSales = totalSales.length;
            this.salesStats.totalQuotations = totalQuotations.length;
            this.salesStats.totalOrders = totalOrders.length;
            this.salesStats.totalRevenue = new Intl.NumberFormat('en-US', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2,
            }).format(totalRevenue.reduce((sum, order) => sum + (order.amount_total || 0), 0));
            this.salesStats.salesPercent = totalOrdersAmount ? (totalSalesAmount / totalOrdersAmount * 100).toFixed(2) : 0;
            this.salesStats.quotationsPercent = totalOrdersAmount ? (totalQuotationsAmount / totalOrdersAmount * 100).toFixed(2) : 0;
            this.salesStats.ordersPercent = 100;
            this.salesStats.revenuePercent = 100;
            console.log("Sales stats updated:", this.salesStats);
        } catch (e) {
            console.error("Failed to fetch sales stats:", e);
            throw new Error("Failed to fetch sales stats: " + e.message);
        }
    }

    goToSalesPage(filter) {
        const domain = [['company_id', '=', this.selectedCompanyId.value]];
        if (this.startDate.value) domain.push(['date_order', '>=', this.startDate.value]);
        if (this.endDate.value) domain.push(['date_order', '<=', this.endDate.value]);
        if (filter === "sale") domain.push(["state", "=", "sale"]);
        else if (filter === "quotation") domain.push(["state", "in", ["draft", "sent"]]);
        else if (filter === "order") domain.push(["state", "in", ["sale", "draft", "sent"]]);
        else if (filter === "all") domain.push(["state", "in", ["sale", "draft", "sent"]]);

        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "sale.order",
            view_mode: "list",
            views: [[false, "list"]],
            target: "current",
            domain: domain,
        });
    }

    // Inventory Methods
    async fetchInventoryData() {
        try {
            const domain = [['company_id', '=', this.selectedCompanyId.value]];
            if (this.startDate.value) domain.push(['write_date', '>=', this.startDate.value]);
            if (this.endDate.value) domain.push(['write_date', '<=', this.endDate.value]);
            const data = await this.orm.searchRead("product.product", domain, ["id", "name", "qty_available", "standard_price"]);
            console.log('Fetched inventory data:', data);
            this.inventoryData.labels = data.map(item => item.name || "Unknown Product");
            this.inventoryData.datasets[0].data = data.map(item => item.qty_available || 0);
            this.inventoryData.datasets[0].label = "Product Stock";
            if (!data.length) {
                console.warn("No inventory data found for the given filters");
            }
        } catch (e) {
            console.error("Failed to fetch inventory data:", e);
            this.inventoryData.labels = [];
            this.inventoryData.datasets[0].data = [];
            throw new Error("Failed to fetch inventory data: " + e.message);
        }
    }

    async fetchInventoryStats() {
        try {
            const domain = [['company_id', '=', this.selectedCompanyId.value]];
            if (this.startDate.value) domain.push(['write_date', '>=', this.startDate.value]);
            if (this.endDate.value) domain.push(['write_date', '<=', this.endDate.value]);
            const [totalProducts, totalStock, totalStockValue, stockMovements] = await Promise.all([
                this.orm.searchRead("product.product", domain, ["id"]),
                this.orm.searchRead("product.product", domain, ["qty_available"]),
                this.orm.searchRead("product.product", domain, ["qty_available", "standard_price"]),
                this.orm.searchRead("stock.move", [...domain, ['state', '=', 'done']], ["id"])
            ]);
            this.inventoryStats.totalProducts = totalProducts.length;
            this.inventoryStats.totalStock = totalStock.reduce((sum, product) => sum + (product.qty_available || 0), 0);
            this.inventoryStats.totalStockValue = totalStockValue.reduce((sum, product) => sum + ((product.qty_available || 0) * (product.standard_price || 0)), 0);
            this.inventoryStats.stockMovements = stockMovements.length;
            console.log("Inventory stats updated:", this.inventoryStats);
        } catch (e) {
            console.error("Failed to fetch inventory stats:", e);
            throw new Error("Failed to fetch inventory stats: " + e.message);
        }
    }

    goToInventoryPage(filter) {
        const domain = [['company_id', '=', this.selectedCompanyId.value]];
        if (this.startDate.value) domain.push(['write_date', '>=', this.startDate.value]);
        if (this.endDate.value) domain.push(['write_date', '<=', this.endDate.value]);
        if (filter === "products") domain.push(["type", "=", "product"]);
        else if (filter === "stock") domain.push(["qty_available", ">", 0]);
        else if (filter === "stock_value") domain.push(["standard_price", ">", 0]);
        else if (filter === "stock_movements") domain.push(["state", "=", "done"]);

        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: filter === "stock_movements" ? "stock.move" : "product.product",
            view_mode: "list",
            views: [[false, "list"]],
            target: "current",
            domain: domain,
        });
    }

    // Purchase Methods
    async fetchPurchaseData() {
        try {
            const domain = [['company_id', '=', this.selectedCompanyId.value]];
            if (this.startDate.value) domain.push(['date_order', '>=', this.startDate.value]);
            if (this.endDate.value) domain.push(['date_order', '<=', this.endDate.value]);
            const data = await this.orm.searchRead("purchase.order.line", domain, ["product_id", "order_id", "price_total"]);
            console.log('Fetched purchase data:', data);
            this.purchaseData.labels = data.map(item => item.order_id[1] || "Unknown Order");
            this.purchaseData.datasets[0].data = data.map(item => item.price_total || 0);
            this.purchaseData.datasets[0].label = "Top Purchase Orders";
            if (!data.length) {
                console.warn("No purchase data found for the given filters");
            }
        } catch (e) {
            console.error("Failed to fetch purchase data:", e);
            this.purchaseData.labels = [];
            this.purchaseData.datasets[0].data = [];
            throw new Error("Failed to fetch purchase data: " + e.message);
        }
    }

    async fetchPurchaseStats() {
        try {
            const domain = [['company_id', '=', this.selectedCompanyId.value]];
            if (this.startDate.value) domain.push(['date_order', '>=', this.startDate.value]);
            if (this.endDate.value) domain.push(['date_order', '<=', this.endDate.value]);
            const [totalPurchases, totalRFQs, totalOrders, totalSpent] = await Promise.all([
                this.orm.searchRead("purchase.order", [...domain, ['state', '=', 'purchase']], ["amount_total"]),
                this.orm.searchRead("purchase.order", [...domain, ['state', '=', 'draft']], ["amount_total"]),
                this.orm.searchRead("purchase.order", [...domain, ['state', 'in', ['purchase', 'draft']]], ["amount_total"]),
                this.orm.searchRead("purchase.order", [...domain, ['state', '=', 'purchase']], ["amount_total"])
            ]);
            this.purchaseStats.totalPurchases = totalPurchases.length;
            this.purchaseStats.totalRFQs = totalRFQs.length;
            this.purchaseStats.totalOrders = totalOrders.length;
            this.purchaseStats.totalSpent = new Intl.NumberFormat('en-US', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2,
            }).format(totalSpent.reduce((sum, order) => sum + (order.amount_total || 0), 0));
            console.log("Purchase stats updated:", this.purchaseStats);
        } catch (e) {
            console.error("Failed to fetch purchase stats:", e);
            throw new Error("Failed to fetch purchase stats: " + e.message);
        }
    }

    goToPurchasesPage(filter) {
        const domain = [['company_id', '=', this.selectedCompanyId.value]];
        if (this.startDate.value) domain.push(['date_order', '>=', this.startDate.value]);
        if (this.endDate.value) domain.push(['date_order', '<=', this.endDate.value]);
        if (filter === "purchase") domain.push(["state", "=", "purchase"]);
        else if (filter === "rfq") domain.push(["state", "=", "draft"]);
        else if (filter === "order") domain.push(["state", "in", ["purchase", "draft"]]);
        else if (filter === "spent") domain.push(["state", "=", "purchase"]);

        this.action.doAction({
            type: "ir.actions.act_window",
            res_model: "purchase.order",
            view_mode: "list",
            views: [[false, "list"]],
            target: "current",
            domain: domain,
        });
    }

    // Filter Handlers
    onStartDateChange(event) {
        this.startDate.value = event.target.value;
        this.fetchAllData();
    }

    onEndDateChange(event) {
        this.endDate.value = event.target.value;
        this.fetchAllData();
    }

    onCompanyChange(event) {
        const newValue = parseInt(event.target.value);
        if (newValue && !isNaN(newValue)) {
            this.selectedCompanyId.value = newValue;
            console.log("Selected company ID:", this.selectedCompanyId.value);
            this.fetchAllData();
        }
    }

    resetFilters() {
        this.startDate.value = "";
        this.endDate.value = "";
        if (this.companies.length > 0) {
            this.selectedCompanyId.value = this.companies[0].id;
        }
        this.error.value = null;
        this.fetchAllData();
    }
}

actionRegistry.add("combined_dashboard", CombinedDashboard);