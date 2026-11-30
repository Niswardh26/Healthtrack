"use strict";

const symptomForm = document.getElementById("symptomForm");
const patientIdInput = document.getElementById("patientId");
const symptomDescriptionInput = document.getElementById("symptomDescription");
const severityInput = document.getElementById("severity");
const submitButton = document.getElementById("submitButton");
const statusMessage = document.getElementById("statusMessage");
const emptyState = document.getElementById("emptyState");
const symptomTable = document.getElementById("symptomTable");
const severityChart = document.getElementById("severityChart");

let selectedPatientId = "";
let dailySeverityData = [];

function showStatus(message) {
    statusMessage.textContent = message;
}

function clearSymptoms() {
    symptomTable.querySelector("tbody").replaceChildren();
    emptyState.hidden = false;
    dailySeverityData = [];
    drawSeverityChart(dailySeverityData);
}

async function readJsonResponse(response) {
    try {
        return await response.json();
    } catch {
        return {};
    }
}

function getErrorMessage(data, response) {
    return data?.error || `Request failed (${response.status}). Please try again.`;
}

function compareSymptomsByTimestamp(first, second) {
    const firstTime = Date.parse(first.timestamp);
    const secondTime = Date.parse(second.timestamp);

    if (Number.isFinite(firstTime) && Number.isFinite(secondTime) && firstTime !== secondTime) {
        return firstTime - secondTime;
    }

    const timestampOrder = String(first.timestamp).localeCompare(String(second.timestamp));
    if (timestampOrder !== 0) {
        return timestampOrder;
    }

    return Number(first.id) - Number(second.id);
}

function renderSymptoms(symptoms) {
    const tableBody = symptomTable.querySelector("tbody");
    const orderedSymptoms = [...symptoms].sort(compareSymptomsByTimestamp);
    tableBody.replaceChildren();

    for (const symptom of orderedSymptoms) {
        const row = document.createElement("tr");
        const descriptionCell = document.createElement("td");
        const severityCell = document.createElement("td");
        const timestampCell = document.createElement("td");

        descriptionCell.textContent = symptom.symptom_description ?? "";
        severityCell.textContent = String(symptom.severity ?? "");
        timestampCell.textContent = symptom.timestamp ?? "";

        row.append(descriptionCell, severityCell, timestampCell);
        tableBody.appendChild(row);
    }

    emptyState.hidden = orderedSymptoms.length > 0;
    dailySeverityData = calculateDailyAverages(orderedSymptoms);
    drawSeverityChart(dailySeverityData);
}

function calculateDailyAverages(symptoms) {
    const today = new Date();
    const todayUtc = Date.UTC(
        today.getUTCFullYear(),
        today.getUTCMonth(),
        today.getUTCDate(),
    );
    const firstDayUtc = todayUtc - 29 * 24 * 60 * 60 * 1000;
    const dailyTotals = new Map();

    for (let dayOffset = 0; dayOffset < 30; dayOffset += 1) {
        const day = new Date(firstDayUtc + dayOffset * 24 * 60 * 60 * 1000);
        dailyTotals.set(day.toISOString().slice(0, 10), { total: 0, count: 0 });
    }

    for (const symptom of symptoms) {
        const date = new Date(symptom.timestamp);
        const severity = Number(symptom.severity);
        if (Number.isNaN(date.getTime()) || !Number.isFinite(severity)) {
            continue;
        }

        const dayKey = date.toISOString().slice(0, 10);
        const dailyTotal = dailyTotals.get(dayKey);
        if (dailyTotal) {
            dailyTotal.total += severity;
            dailyTotal.count += 1;
        }
    }

    return [...dailyTotals.entries()].map(([date, dailyTotal]) => ({
        date,
        average: dailyTotal.count > 0 ? dailyTotal.total / dailyTotal.count : null,
    }));
}

function drawSeverityChart(dailyData) {
    const context = severityChart.getContext("2d");
    const bounds = severityChart.getBoundingClientRect();
    const width = Math.max(bounds.width, 280);
    const height = Math.max(bounds.height, 190);
    const pixelRatio = window.devicePixelRatio || 1;

    severityChart.width = Math.round(width * pixelRatio);
    severityChart.height = Math.round(height * pixelRatio);
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    context.clearRect(0, 0, width, height);

    const plot = {
        left: 42,
        right: width - 16,
        top: 16,
        bottom: height - 38,
    };
    const plotWidth = plot.right - plot.left;
    const plotHeight = plot.bottom - plot.top;

    context.font = "12px sans-serif";
    context.textAlign = "right";
    context.textBaseline = "middle";
    context.strokeStyle = "#d7e1e9";
    context.fillStyle = "#617383";

    for (let severity = 0; severity <= 10; severity += 2) {
        const y = plot.bottom - (severity / 10) * plotHeight;
        context.beginPath();
        context.moveTo(plot.left, y);
        context.lineTo(plot.right, y);
        context.stroke();
        context.fillText(String(severity), plot.left - 8, y);
    }

    context.textAlign = "center";
    context.textBaseline = "top";
    for (let index = 0; index < dailyData.length; index += 6) {
        const x = plot.left + (index / (dailyData.length - 1)) * plotWidth;
        const date = new Date(`${dailyData[index].date}T00:00:00Z`);
        context.fillText(
            `${date.getUTCMonth() + 1}/${date.getUTCDate()}`,
            x,
            plot.bottom + 10,
        );
    }

    if (!dailyData.some((day) => day.average !== null)) {
        context.fillStyle = "#617383";
        context.textAlign = "center";
        context.textBaseline = "middle";
        context.fillText("No symptom data in the last 30 days", width / 2, plot.top + plotHeight / 2);
        return;
    }

    context.strokeStyle = "#176b87";
    context.fillStyle = "#176b87";
    context.lineWidth = 2;
    context.beginPath();
    let hasCurrentLine = false;

    dailyData.forEach((day, index) => {
        if (day.average === null) {
            hasCurrentLine = false;
            return;
        }

        const x = plot.left + (index / (dailyData.length - 1)) * plotWidth;
        const y = plot.bottom - (day.average / 10) * plotHeight;
        if (hasCurrentLine) {
            context.lineTo(x, y);
        } else {
            context.moveTo(x, y);
            hasCurrentLine = true;
        }
    });
    context.stroke();

    dailyData.forEach((day, index) => {
        if (day.average === null) {
            return;
        }

        const x = plot.left + (index / (dailyData.length - 1)) * plotWidth;
        const y = plot.bottom - (day.average / 10) * plotHeight;
        context.beginPath();
        context.arc(x, y, 3.5, 0, Math.PI * 2);
        context.fill();
    });
}

async function refreshSymptomHistory(patientId = selectedPatientId) {
    const normalizedPatientId = patientId.trim();
    if (!normalizedPatientId) {
        selectedPatientId = "";
        clearSymptoms();
        return;
    }

    selectedPatientId = normalizedPatientId;
    try {
        const response = await fetch(
            `/api/symptoms/${encodeURIComponent(selectedPatientId)}`,
        );
        const data = await readJsonResponse(response);
        if (!response.ok) {
            throw new Error(getErrorMessage(data, response));
        }
        if (!Array.isArray(data)) {
            throw new Error("The symptom history response was not a list.");
        }

        renderSymptoms(data);
    } catch (error) {
    showStatus(
        error instanceof TypeError
            ? "Could not load symptom history. Check your connection."
            : `Could not load symptom history: ${error.message}`
    );
}
}

symptomForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const patientId = patientIdInput.value.trim();
    const symptomDescription = symptomDescriptionInput.value.trim();
    const severity = Number(severityInput.value);

    if (!patientId) {
        showStatus("Enter a patient ID.");
        patientIdInput.focus();
        return;
    }
    if (!symptomDescription) {
        showStatus("Enter a symptom description.");
        symptomDescriptionInput.focus();
        return;
    }
    if (!Number.isInteger(severity) || severity < 1 || severity > 10) {
        showStatus("Choose a severity from 1 to 10.");
        severityInput.focus();
        return;
    }

    submitButton.disabled = true;
    showStatus("Saving symptom...");

    try {
        const response = await fetch("/api/symptoms", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                patient_id: patientId,
                symptom_description: symptomDescription,
                severity,
            }),
        });
        const data = await readJsonResponse(response);

        if (!response.ok) {
            throw new Error(getErrorMessage(data, response));
        }

        selectedPatientId = patientId;
        patientIdInput.value = patientId;
        symptomDescriptionInput.value = "";
        severityInput.value = "";
        showStatus("Symptom saved successfully.");
        await refreshSymptomHistory();
    } catch (error) {
        showStatus(
            error instanceof TypeError
                ? "Could not connect to the server. Check your connection and try again."
                : error.message,
        );
    } finally {
        submitButton.disabled = false;
    }
});

patientIdInput.addEventListener("change", () => {
    selectedPatientId = patientIdInput.value.trim();
    showStatus("");
    refreshSymptomHistory();
});

window.addEventListener("resize", () => drawSeverityChart(dailySeverityData));
window.refreshSymptomHistory = refreshSymptomHistory;
drawSeverityChart(dailySeverityData);