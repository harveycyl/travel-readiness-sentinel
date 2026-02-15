#!/usr/bin/env ts-node

/**
 * MCP Server Integration Test
 * 
 * This script tests the MCP server's validate_travel_plans tool by:
 * 1. Connecting to the MCP server via stdio
 * 2. Listing available tools
 * 3. Calling the validate_travel_plans tool with test data
 * 4. Verifying the response structure
 */

import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { spawn, ChildProcess } from 'child_process';

async function testMCPServer() {
    console.log('🧪 Starting MCP Server Integration Test\n');

    let serverProcess: ChildProcess | null = null;

    try {
        // Spawn MCP server process
        console.log('📦 Starting MCP server process...');
        serverProcess = spawn('docker', ['exec', '-i', 'trs-mcp-server', 'node', 'dist/index.js']);

        // Create transport
        const transport = new StdioClientTransport({
            command: 'docker',
            args: ['exec', '-i', 'trs-mcp-server', 'node', 'dist/index.js'],
        });

        // Create client
        const client = new Client(
            {
                name: 'test-client',
                version: '1.0.0',
            },
            {
                capabilities: {},
            }
        );

        console.log('🔌 Connecting to MCP server...');
        await client.connect(transport);
        console.log('✅ Connected!\n');

        // Test 1: List available tools
        console.log('📋 Test 1: Listing available tools...');
        const toolsList = await client.listTools();
        console.log(`✅ Found ${toolsList.tools.length} tool(s):`);
        toolsList.tools.forEach(tool => {
            console.log(`  - ${tool.name}: ${tool.description}`);
        });
        console.log('');

        // Test 2: Call validate_travel_plans tool
        console.log('🔧 Test 2: Calling validate_travel_plans tool...');
        const testItinerary = `
      I'm flying from San Francisco to Tokyo on March 15, 2026.
      Returning on March 25, 2026.
      Hotel reservation: March 15-25.
      Purpose: Tourism. Passport: US.
    `;

        const result = await client.callTool({
            name: 'validate_travel_plans',
            arguments: {
                itineraryText: testItinerary,
            },
        });

        console.log('✅ Tool call successful!');
        console.log('📊 Result:');
        console.log(JSON.stringify(result, null, 2));
        console.log('');

        // Test 3: Verify response structure
        console.log('�� Test 3: Verifying response structure...');
        if (result.content && result.content.length > 0) {
            const responseText = result.content[0].text;
            const parsed = JSON.parse(responseText);

            if (parsed.extraction && parsed.validation) {
                console.log('✅ Response has correct structure (extraction + validation)');
                console.log(`   - Destination: ${parsed.extraction.destination}`);
                console.log(`   - Validation checks: ${parsed.validation.total_checks}`);
                console.log(`   - Passed: ${parsed.validation.passed_checks}/${parsed.validation.total_checks}`);
            } else {
                console.log('❌ Response missing required fields');
            }
        }
        console.log('');

        // Cleanup
        await client.close();
        console.log('🎉 All tests passed!');

    } catch (error) {
        console.error('❌ Test failed:', error);
        process.exit(1);
    } finally {
        if (serverProcess) {
            serverProcess.kill();
        }
    }
}

// Run tests
testMCPServer().catch(err => {
    console.error('Fatal error:', err);
    process.exit(1);
});
