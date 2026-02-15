import axios from 'axios';

const API_BASE_URL = process.env.PYTHON_API_URL || 'http://api:8000';

export async function callPythonApi(endpoint: string, data: any) {
    try {
        const response = await axios.post(`${API_BASE_URL}${endpoint}`, data, {
            headers: {
                'Content-Type': 'application/json',
            },
            timeout: 30000, // 30s timeout for LLM processing
        });

        return response.data;
    } catch (error) {
        if (axios.isAxiosError(error)) {
            throw new Error(`Python API error: ${error.message}`);
        }
        throw error;
    }
}
