
/* ==========================================
   PAK-SMOG AI - Dashboard Frontend
   Demonstration data only
========================================== */

const cityData = [
    { name: "Lahore", aqi: 162, status: "Unhealthy" },
    { name: "Karachi", aqi: 78, status: "Moderate" },
    { name: "Islamabad", aqi: 95, status: "Moderate" },
    { name: "Peshawar", aqi: 185, status: "Unhealthy" },
    { name: "Faisalabad", aqi: 210, status: "Very Unhealthy" },
    { name: "Multan", aqi: 175, status: "Unhealthy" },
    { name: "Quetta", aqi: 63, status: "Moderate" },
    { name: "Gujranwala", aqi: 195, status: "Unhealthy" },
    { name: "Rawalpindi", aqi: 105, status: "Unhealthy for Sensitive Groups" },
    { name: "Hyderabad", aqi: 82, status: "Moderate" }
];

function dashboardText(key) {
    const lang = window.currentLanguage || "en";
    return window.translations?.[lang]?.[key] || key;
}

function getStatusKey(status) {
    const statusKeys = {
        "Good": "good",
        "Moderate": "moderate",
        "Unhealthy for Sensitive Groups": "sensitive",
        "Unhealthy": "unhealthy",
        "Very Unhealthy": "veryUnhealthy",
        "Hazardous": "hazardous"
    };

    return statusKeys[status] || "moderate";
}

function getTranslatedStatus(status) {
    return dashboardText(getStatusKey(status));
}

function getRiskClass(aqi) {
    if (aqi <= 50) return "good";
    if (aqi <= 100) return "moderate";
    if (aqi <= 150) return "sensitive";
    if (aqi <= 200) return "unhealthy";
    if (aqi <= 300) return "very-unhealthy";
    return "hazardous";
}

// CITY RISK INTELLIGENCE

function renderCityCards() {

    const container = document.getElementById("city-risk-cards");

    if (!container) return;

    const cityImages = {
        "Lahore": "lahore.jpg",
        "Karachi": "karachi.jpg",
        "Islamabad": "islamabad.jpg",
        "Peshawar": "peshawar.jpg",
        "Faisalabad": "faisalabad.jpg",
        "Multan": "multan.jpg",
        "Quetta": "quetta.jpg",
        "Gujranwala": "gujranwala.jpg",
        "Rawalpindi": "rawalpindi.jpg",
        "Hyderabad": "hyderabad.jpg"
    };

    container.innerHTML = cityData.map(city => `
        <div class="city-risk-card">

            <img
                class="city-image"
                src="/static/images/${cityImages[city.name]}"
                alt="${city.name}"
            >

            <div class="city-card-info">

                <h3>${city.name}</h3>

                <span class="risk-status ${getRiskClass(city.aqi)}">
                    ${getTranslatedStatus(city.status)}
                </span>

                <div class="city-aqi">
                    <strong>${city.aqi}</strong>
                    <small>${dashboardText("usAqi")}</small>
                </div>

            </div>

        </div>
    `).join("");
}

// EARLY WARNING CENTER

async function renderWarnings() {

    const container = document.getElementById("early-warning");

    if (!container) return;

    try {

        const response = await fetch("/api/forecast");

        if (!response.ok) {
            throw new Error("Warning API request failed.");
        }

        const forecastData = await response.json();

        const warnings = forecastData.warnings;

        if (!Array.isArray(warnings) || warnings.length === 0) {
            container.textContent = "No forecast warnings available.";
            return;
        }

        container.innerHTML = warnings.map(city => {

            const aqi = Number(city.max_predicted_aqi);

            const riskClass = getRiskClass(aqi);

            return `
                <div class="warning-item">
                    <h3>${city.city}</h3>

                    <p>
                        ${city.aqi_category}
                    </p>

                    <strong>
                        ${aqi.toFixed(1)} ${dashboardText("aqiLabel")}
                    </strong>

                    <p>
                        Peak Forecast: Hour ${city.peak_hour}
                    </p>

                    <p>
                        ${city.health_warning}
                    </p>
                </div>
            `;

        }).join("");

    } catch (error) {

        console.error("Warning center error:", error);

        container.textContent = "Unable to load forecast warnings.";

    }
}


// WEATHER ANALYSIS

function renderWeather() {

    const container = document.getElementById("weather-analysis");

    if (!container) return;

    container.innerHTML = `
        <p>${dashboardText("weatherDescription")}</p>

        <div class="weather-placeholder">

            <span>
                <i class="fa-solid fa-temperature-half"></i><br>
                ${dashboardText("temperature")}
            </span>

            <span>
                <i class="fa-solid fa-droplet"></i><br>
                ${dashboardText("humidity")}
            </span>

            <span>
                <i class="fa-solid fa-wind"></i><br>
                ${dashboardText("wind")}
            </span>

            <span>
                <i class="fa-solid fa-cloud-rain"></i><br>
                ${dashboardText("precipitation")}
            </span>

        </div>
    `;
}

// // ML MODEL INSIGHTS

function renderMLInsights() {

    const container = document.getElementById("ml-insights");

    if (!container) return;

    container.innerHTML = `
        <div class="ml-info">

            <h3>Hist Gradient Boosting</h3>

            <p>${dashboardText("selectedModel")}</p>

            <div class="ml-detail">
                <span>${dashboardText("forecastHorizon")}</span>
                <strong>${dashboardText("hours24")}</strong>
            </div>

            <div class="ml-detail">
                <span>${dashboardText("inputFeatures")}</span>
                <strong>49</strong>
            </div>

            <div class="ml-detail">
                <span>${dashboardText("modelScore")}</span>
                <strong>91.95%</strong>
            </div>

        </div>
    `;
}

// PAKISTAN MAP

let pakistanMap = null;

function renderPakistanMap() {

    const mapElement = document.getElementById("pakistan-map");

    if (!mapElement || typeof L === "undefined") return;

    // Remove previous map before recreating
    if (pakistanMap) {
        pakistanMap.remove();
        pakistanMap = null;
    }

    pakistanMap = L.map("pakistan-map").setView([30.3753, 69.3451], 5);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(pakistanMap);

    const locations = [
        { name: "Lahore", lat: 31.5204, lng: 74.3587 },
        { name: "Karachi", lat: 24.8607, lng: 67.0011 },
        { name: "Islamabad", lat: 33.6844, lng: 73.0479 },
        { name: "Peshawar", lat: 34.0151, lng: 71.5249 },
        { name: "Faisalabad", lat: 31.4504, lng: 73.1350 },
        { name: "Multan", lat: 30.1575, lng: 71.5249 },
        { name: "Quetta", lat: 30.1798, lng: 66.9750 },
        { name: "Gujranwala", lat: 32.1877, lng: 74.1945 },
        { name: "Rawalpindi", lat: 33.5651, lng: 73.0169 },
        { name: "Hyderabad", lat: 25.3960, lng: 68.3578 }
    ];

    locations.forEach(location => {

        const city = cityData.find(item => item.name === location.name);

        if (!city) return;

        L.circleMarker([location.lat, location.lng], {
            radius: 7,
            color: "#ffffff",
            weight: 2,
            fillColor: city.aqi > 200 ? "#e74c3c" :
                       city.aqi > 150 ? "#f39c12" : "#18a875",
            fillOpacity: 0.95
        })
        .addTo(pakistanMap)
        .bindPopup(`
            <strong>${city.name}</strong><br>
            ${dashboardText("aqiLabel")}: ${city.aqi}<br>
            ${getTranslatedStatus(city.status)}<br>
            <small>${dashboardText("demonstration")}</small>
        `);
    });

    setTimeout(() => pakistanMap.invalidateSize(), 300);
}

/// 24-HOUR FORECAST CHART

let forecastChart = null;

async function renderForecastChart() {

    const canvas = document.getElementById("aqiChart");

    if (!canvas || typeof Chart === "undefined") return;

    try {

        const response = await fetch("/api/forecast");

        if (!response.ok) {
            throw new Error("Forecast API request failed.");
        }

        const forecastData = await response.json();

        if (!Array.isArray(forecastData.predictions) ||
            forecastData.predictions.length === 0) {
            throw new Error("Forecast predictions are unavailable.");
        }

        // Calculate average AQI of all 10 cities
        const averageAQI = Array.from(
            { length: 24 },
            (_, index) => {

                const key = `hour_${index + 1}_aqi`;

                const values = forecastData.predictions
                    .map(city => Number(city[key]))
                    .filter(value => Number.isFinite(value));

                if (values.length === 0) return null;

                const average = values.reduce(
                    (sum, value) => sum + value, 0
                ) / values.length;

                return Number(average.toFixed(2));
            }
        );

        const hours = Array.from(
            { length: 24 },
            (_, index) => `Hour ${index + 1}`
        );

        if (forecastChart) {
            forecastChart.destroy();
            forecastChart = null;
        }

        forecastChart = new Chart(canvas, {

            type: "line",

            data: {
                labels: hours,

                datasets: [{
                    label: "10-City Average AQI Forecast",
                    data: averageAQI,
                    borderColor: "#2878df",
                    backgroundColor: "rgba(40, 120, 223, 0.12)",
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2,
                    pointRadius: 2,
                    spanGaps: false
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: {
                        display: true,
                        position: "top"
                    }
                },

                scales: {

                    y: {
                        beginAtZero: true,

                        title: {
                            display: true,
                            text: "US AQI"
                        }
                    },

                    x: {
                        ticks: {
                            maxTicksLimit: 8
                        }
                    }
                }
            }
        });

    } catch (error) {

        console.error("Forecast chart error:", error);

    }
}

// REFRESH ALL DYNAMIC TEXT WHEN LANGUAGE CHANGES

window.refreshDashboardLanguage = function () {

    renderCityCards();
    renderWarnings();
    renderWeather();
    renderMLInsights();
    renderPakistanMap();
    renderForecastChart();

};

// INITIALIZE ALL COMPONENTS

document.addEventListener("DOMContentLoaded", () => {

    renderCityCards();
    renderWarnings();
    renderWeather();
    renderMLInsights();
    renderPakistanMap(
        
    );
    renderForecastChart();

});

// SIDEBAR NAVIGATION FUNCTIONALITY

document.querySelectorAll(".sidebar-nav a").forEach((link, index) => {

    const sectionIds = [
        "overview",
        "city-risk-cards",
        "aqiChart",
        "early-warning",
        "weather-analysis",
        "historical-analytics",
        "ml-insights",
        "settings"
    ];
    // CURRENT DATE AND TIME

function updateDateTime() {

    const dateElement = document.getElementById("currentDateTime");

    if (!dateElement) return;

    const now = new Date();

    const formattedDate = now.toLocaleString("en-PK", {
        day: "2-digit",
        month: "short",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: true,
        timeZone: "Asia/Karachi"
    });

    dateElement.textContent = formattedDate;
}

document.addEventListener("DOMContentLoaded", () => {

    updateDateTime();

    setInterval(updateDateTime, 60000);

});

    link.addEventListener("click", function (event) {

        event.preventDefault();

        const target = document.getElementById(sectionIds[index]);

        if (target) {

            target.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });

            document.querySelectorAll(".sidebar-nav a").forEach(item => {
                item.classList.remove("active");
            });

            this.classList.add("active");

        } else {

            console.log("Section not available yet:", sectionIds[index]);

        }
    });
});
