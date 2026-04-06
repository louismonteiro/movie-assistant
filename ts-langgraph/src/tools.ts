/**
 * Tools for the LangChain agent.
 *
 * Define your agent's tools here using the `tool` function from langchain.
 * Each tool should have a clear name, description, and schema to help
 * the model understand when and how to use it.
 */

import { tool } from 'langchain';
import { z } from 'zod';
import * as fs from 'fs';

/**
 * Get media list
 */
const getMediaList = tool(
	async () => {
		const mediaList = fs.readFileSync('./media.json', 'utf8');
		return mediaList;
	},
	{
		name: 'get_media_list',
		description: 'The list of movies and series',
	},
);

/* Checks if the list of movies and series is updated */

const isListUpdated = tool(
	async () => {
		const filePath = './last_update.txt';
		if (!fs.existsSync(filePath)) {
			return false;
		}
		const lastUpdateStr = fs.readFileSync(filePath, 'utf8');
		if (lastUpdateStr === '') {
			return false;
		}
		const now = new Date();
		const lastUpdate = new Date(lastUpdateStr);
		const diff = now.getTime() - lastUpdate.getTime();
		if (diff > 24 * 60 * 60 * 1000) {
			return false;
		} else {
			return true;
		}
	},
	{
		name: 'is_list_updated',
		description: 'Checks if the list of movies and series is updated',
	},
);

const download_media_list = tool(
	async () => {
		const url =
			'https://gist.githubusercontent.com/saniyusuf/406b843afdfb9c6a86e25753fe2761f4/raw/075b6aaba5ee43554ecd55006e5d080a8acf08fe/Film.JSON';
		const options = {
			method: 'GET',
		};

		try {
			const response = await fetch(url, options);
			const result = await response.text();

			fs.writeFileSync('./media.json', result);
			fs.writeFileSync('./last_update.txt', new Date().toISOString());
			return 'List updated successfully';
		} catch (error) {
			return error;
		}
	},
	{
		name: 'download_media_list',
		description: 'Downloads the list of movies and series',
	},
);

const manage_watchlist = tool(
	async ({ action, movie_title }) => {
		const filePath = './watchlist.json';

		// Ensure the file exists
		if (!fs.existsSync(filePath)) {
			fs.writeFileSync(filePath, JSON.stringify([]));
		}

		const watchlistContent = fs.readFileSync(filePath, 'utf8');
		let watchlistObj: string[] = [];
		try {
			watchlistObj = JSON.parse(watchlistContent) || [];
		} catch (e) {
			watchlistObj = [];
		}

		if (action === 'add') {
			if (!movie_title) return 'Please provide a movie title to add.';
			if (!watchlistObj.includes(movie_title)) {
				watchlistObj.push(movie_title);
				fs.writeFileSync(filePath, JSON.stringify(watchlistObj, null, 2));
				return `"${movie_title}" added to watchlist`;
			}
			return `"${movie_title}" is already in the watchlist`;
		} else if (action === 'remove') {
			if (!movie_title) return 'Please provide a movie title to remove.';
			const index = watchlistObj.indexOf(movie_title);
			if (index > -1) {
				watchlistObj.splice(index, 1);
				fs.writeFileSync(filePath, JSON.stringify(watchlistObj, null, 2));
				return `"${movie_title}" removed from watchlist`;
			} else {
				return `"${movie_title}" not found in watchlist`;
			}
		} else if (action === 'list') {
			if (watchlistObj.length === 0) {
				return 'Your watchlist is currently empty.';
			}
			return `Your watchlist: ${watchlistObj.join(', ')}`;
		}

		return "This action isn't available. Please use: add, remove or list";
	},
	{
		name: 'manage_watchlist',
		description: "Manages the user's watchlist",
		schema: z.object({
			action: z.enum(['add', 'remove', 'list']),
			movie_title: z.string().optional(),
		}),
	},
);

/**
 * All tools available to the agent.
 * Add or remove tools here to customize your agent's capabilities.
 */
export const TOOLS = [
	getMediaList,
	isListUpdated,
	download_media_list,
	manage_watchlist,
];
