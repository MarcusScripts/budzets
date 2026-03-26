const revealItems = document.querySelectorAll("[data-reveal]");
const charts = document.querySelectorAll("[data-chart]");

const revealObserver = new IntersectionObserver(
    (entries) => {
        entries.forEach((entry) => {
            if (entry.isIntersecting) {
                entry.target.classList.add("is-visible");
                revealObserver.unobserve(entry.target);
            }
        });
    },
    { threshold: 0.12 }
);

revealItems.forEach((item) => revealObserver.observe(item));

const formatMoney = (value) =>
    `${Number(value).toLocaleString("lv-LV", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
    })} EUR`;

const createSvg = (width, height, content) =>
    `<svg viewBox="0 0 ${width} ${height}" fill="none" xmlns="http://www.w3.org/2000/svg">${content}</svg>`;

const renderLineChart = (element) => {
    const labels = JSON.parse(element.dataset.labels || "[]");
    const income = JSON.parse(element.dataset.income || "[]");
    const expenses = JSON.parse(element.dataset.expenses || "[]");
    const values = [...income, ...expenses];
    const maxValue = Math.max(...values, 1);
    const width = 640;
    const height = 280;
    const left = 52;
    const right = 20;
    const top = 24;
    const bottom = 44;
    const chartWidth = width - left - right;
    const chartHeight = height - top - bottom;
    const stepX = labels.length > 1 ? chartWidth / (labels.length - 1) : chartWidth;

    const toPoint = (value, index) => {
        const x = left + stepX * index;
        const y = top + chartHeight - (value / maxValue) * chartHeight;
        return `${x},${y}`;
    };

    const grid = Array.from({ length: 5 }, (_, index) => {
        const y = top + (chartHeight / 4) * index;
        return `<line x1="${left}" y1="${y}" x2="${width - right}" y2="${y}" stroke="rgba(148,163,184,0.12)" />`;
    }).join("");

    const incomePath = income.map(toPoint).join(" ");
    const expensePath = expenses.map(toPoint).join(" ");

    const areaPath = (series) => {
        const points = series.map(toPoint);
        if (!points.length) return "";
        const first = points[0].split(",");
        const last = points[points.length - 1].split(",");
        return `M ${first[0]} ${top + chartHeight} L ${points.join(" L ")} L ${last[0]} ${top + chartHeight} Z`;
    };

    const dots = income
        .map((value, index) => {
            const [x, y] = toPoint(value, index).split(",");
            return `<circle cx="${x}" cy="${y}" r="4" fill="#34d399" />`;
        })
        .join("") +
        expenses
            .map((value, index) => {
                const [x, y] = toPoint(value, index).split(",");
                return `<circle cx="${x}" cy="${y}" r="4" fill="#f59e0b" />`;
            })
            .join("");

    const labelMarks = labels
        .map((label, index) => {
            const x = left + stepX * index;
            return `<text x="${x}" y="${height - 16}" fill="#92a2bd" font-size="11" text-anchor="middle">${label.slice(5)}</text>`;
        })
        .join("");

    element.innerHTML =
        createSvg(
            width,
            height,
            `
                ${grid}
                <path d="${areaPath(income)}" fill="rgba(52,211,153,0.08)" />
                <path d="${areaPath(expenses)}" fill="rgba(245,158,11,0.08)" />
                <polyline points="${incomePath}" stroke="#34d399" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
                <polyline points="${expensePath}" stroke="#f59e0b" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
                ${dots}
                ${labelMarks}
            `
        ) +
        `
            <div class="chart-legend">
                <span><i class="legend-dot" style="background:#34d399"></i>Ienākumi</span>
                <span><i class="legend-dot" style="background:#f59e0b"></i>Izdevumi</span>
            </div>
        `;
};

const renderDonutChart = (element) => {
    const income = Number(element.dataset.income || "0");
    const expenses = Number(element.dataset.expenses || "0");
    const total = Math.max(income + expenses, 1);
    const incomeAngle = (income / total) * 360;

    element.innerHTML = `
        <div class="donut-wrap">
            <div
                class="donut-chart"
                style="background: conic-gradient(#34d399 0deg ${incomeAngle}deg, #f59e0b ${incomeAngle}deg 360deg)"
            >
                <div class="donut-core">
                    <strong>${formatMoney(total)}</strong>
                    <span>Kopā</span>
                </div>
            </div>
        </div>
        <div class="chart-legend">
            <span><i class="legend-dot" style="background:#34d399"></i>Ienākumi ${formatMoney(income)}</span>
            <span><i class="legend-dot" style="background:#f59e0b"></i>Izdevumi ${formatMoney(expenses)}</span>
        </div>
    `;
};

const renderBarsChart = (element) => {
    const labels = JSON.parse(element.dataset.labels || "[]");
    const values = JSON.parse(element.dataset.values || "[]");

    if (!labels.length) {
        element.innerHTML = '<div class="chart-empty">Nav pietiekami daudz datu grafikam.</div>';
        return;
    }

    const maxValue = Math.max(...values, 1);
    element.innerHTML = `
        <div class="bars-list">
            ${labels
                .map((label, index) => {
                    const width = `${(values[index] / maxValue) * 100}%`;
                    return `
                        <div class="bar-row">
                            <div class="bar-meta">
                                <span>${label}</span>
                                <strong>${formatMoney(values[index])}</strong>
                            </div>
                            <div class="bar-track">
                                <div class="bar-fill" style="width:${width}"></div>
                            </div>
                        </div>
                    `;
                })
                .join("")}
        </div>
    `;
};

charts.forEach((chart) => {
    const type = chart.dataset.chart;
    if (type === "line") renderLineChart(chart);
    if (type === "donut") renderDonutChart(chart);
    if (type === "bars") renderBarsChart(chart);
});
