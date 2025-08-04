/** @odoo-module **/

import { Component, useRef, onMounted, onWillUnmount } from "@odoo/owl";

export class ChartRenderer extends Component {
    static template = "combined_dashboard.ChartRenderer";

    setup() {
        this.canvasRef = useRef("chart");
        this.chartInstance = null;

        onMounted(() => {
            this.renderChart();
        });

        onWillUnmount(() => {
            if (this.chartInstance) {
                this.chartInstance.destroy();
            }
        });
    }

    getResponsiveFontSize() {
        const width = window.innerWidth;
        if (width <= 576) return 8;
        if (width <= 768) return 10;
        return 12;
    }

    getResponsiveRotation() {
        const width = window.innerWidth;
        if (width <= 576) return 60;
        return 45;
    }

    assignColorsToDataset(dataset) {
        const baseColors = [
            "#FF6384", "#36A2EB", "#FFCE56", "#4BC0C0",
            "#9966FF", "#FF9F40", "#00C49F", "#E91E63",
            "#3F51B5", "#8BC34A", "#CDDC39", "#FFC107", "#795548"
        ];
        if (dataset.data && dataset.data.length > 0) {
            const count = dataset.data.length;
            dataset.backgroundColor = dataset.backgroundColor || Array.from({ length: count }, (_, i) => baseColors[i % baseColors.length]);
            dataset.borderColor = dataset.borderColor || dataset.backgroundColor.map(color => color);
        }
    }

    renderChart() {
        if (!this.canvasRef.el || !window.Chart) {
            console.error("Chart.js or canvas not available:", {
                canvas: !!this.canvasRef.el,
                chartJs: !!window.Chart,
            });
            return;
        }

        const data = JSON.parse(JSON.stringify(this.props.data));
        if (!data || !data.labels || !data.datasets || !data.datasets[0]) {
            console.error("Invalid chart data:", data);
            return;
        }

        this.assignColorsToDataset(data.datasets[0]);

        this.chartInstance = new window.Chart(this.canvasRef.el.getContext("2d"), {
            type: this.props.type || "bar",
            data: data,
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: {
                        display: true,
                        text: this.props.title || "Chart",
                        font: { size: 16 },
                    },
                    legend: { display: true },
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: !!this.props.y_title,
                            text: this.props.y_title || "",
                        },
                    },
                    x: {
                        title: {
                            display: !!this.props.x_title,
                            text: this.props.x_title || "",
                        },
                        ticks: {
                            autoSkip: false,
                            maxRotation: this.getResponsiveRotation(),
                            minRotation: this.getResponsiveRotation(),
                            font: { size: this.getResponsiveFontSize() },
                        },
                    },
                },
                onClick: (event, elements) => {
                    if (elements.length > 0 && this.props.onChartClick) {
                        const index = elements[0].index;
                        const label = data.labels[index];
                        const datasetLabel = data.datasets[0].label;
                        this.props.onChartClick({ chartType: this.props.type, label, datasetLabel });
                    }
                },
            },
        });
    }
}