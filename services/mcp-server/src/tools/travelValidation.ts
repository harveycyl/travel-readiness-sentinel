import { z } from 'zod';
import { callPythonApi } from '../clients/pythonApi.js';

const inputSchema = z.object({
    itineraryText: z.string().describe('Unstructured travel itinerary text'),
});

export const validateTravelPlansTool = {
    definition: {
        name: 'validate_travel_plans',
        description: 'Extract and validate travel itinerary from unstructured text. Returns validation results for date alignment, accommodation coverage, and travel documents.',
        inputSchema: {
            type: 'object',
            properties: {
                itineraryText: {
                    type: 'string',
                    description: 'Unstructured travel information (email, message, etc.)',
                },
            },
            required: ['itineraryText'],
        },
    },

    async execute(args: unknown) {
        const parsed = inputSchema.parse(args);

        try {
            const result = await callPythonApi('/ai/extract-and-validate', {
                text: parsed.itineraryText,
            });

            return {
                content: [
                    {
                        type: 'text',
                        text: JSON.stringify(result, null, 2),
                    },
                ],
            };
        } catch (error) {
            const errorMessage = error instanceof Error ? error.message : 'Unknown error';
            return {
                content: [
                    {
                        type: 'text',
                        text: `Error: ${errorMessage}`,
                    },
                ],
                isError: true,
            };
        }
    },
};
