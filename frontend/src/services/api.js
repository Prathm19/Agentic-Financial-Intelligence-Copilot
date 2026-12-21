import axios from "axios";

const API = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL || "",
    timeout: 240000,
});

export const getHealth = async () => {
    const response = await API.get("/health");
    return response.data;
};

export const getCompanies = async () => {
    const response = await API.get("/companies");
    return response.data;
};

export const sendChatMessage = async (question) => {
    const response = await API.post("/api/v1/chat", {
        question,
    });

    return response.data;
};

// Retrieve available financial years for a company
export const getFinancialYears = async (ticker) => {
    const response = await API.get(
        `/api/v1/analytics/${ticker}/years`
    );

    return response.data;
};

// Retrieve calculated KPIs and financial values
export const getCompanyAnalytics = async (
    ticker,
    financialYear
) => {
    const response = await API.get(
        `/api/v1/analytics/${ticker}/${financialYear}`
    );

    return response.data;
};

export default API;
