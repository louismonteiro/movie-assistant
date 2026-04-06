/**
 * LangChain Agent - Entry Point
 *
 * This file provides a simple CLI interface for testing the agent locally.
 * Run with: pnpm start
 */

import 'dotenv/config';
import { agent } from './agent.js';

console.log('🤖 Movie Assistant Agent Started\n');
console.log('Let me help you with:');
console.log('  • Find the right movie or series for you');
console.log('  • Manage your watchlist\n');

// Example conversation
const questions = [
	'Do you have any movies or series from the 90s?',
	'Add the movie The Matrix to my watchlist',
	'Remove the movie The Matrix from my watchlist',
	'List my watchlist',
];

for (const question of questions) {
	console.log(`📝 User: ${question}\n`);

	try {
		const result = await agent.invoke({
			messages: [{ role: 'user', content: question }],
		});

		// The result contains the agent's response
		console.log(`🤖 Agent: ${result.messages.at(-1)?.content}\n`);
		console.log('─'.repeat(50) + '\n');
	} catch (error) {
		console.error('Error:', error);
	}
}
