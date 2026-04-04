import { FunctionTool, LlmAgent } from '@google/adk';
import { z } from 'zod';
import * as fs from 'fs';

// the list of the movies and series is saved on a json file called media.json
// the moment the list is downloaded, we save the timestamp into a file
// if the list is older than 24 hours, we update it

const getMediaList = new FunctionTool({
	name: 'get_media_list',
	description: 'The list of movies and series',
	execute: () => {
		const mediaList = fs.readFileSync('./media.json', 'utf8');
		return mediaList;
	},
});

const isListUpdated = new FunctionTool({
	name: 'is_list_updated',
	description: 'Checks if the list of movies and series is updated',
	execute: () => {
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
});

const download_media_list = new FunctionTool({
	name: 'download_media_list',
	description: 'Downloads the list of movies and series',
	execute: async () => {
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
});

const manage_watchlist = new FunctionTool({
	name: 'manage_watchlist',
	description: "Manages the user's watchlist",
	parameters: z.object({
		action: z.enum(['add', 'remove', 'list']),
		movie_title: z.string().optional(),
	}),
	execute: async ({ action, movie_title }) => {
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
	},
});

export const rootAgent = new LlmAgent({
	name: 'movie_series_selection_assistant',
	model: process.env.MODEL,
	description: 'Tells the current time in a specified city.',
	instruction: `You are a helpful assistant that find the right movie or series for the user to watch.
                - first you check if the list is updated using the is_list_updated tool
                - if the list is updated, you update it using the get_media_list tool
                - if the list is not updated, you update it using the download_media_list tool
                - use the manage_watchlist to manage user's watchlist by taking action add, remove or list
                - you ask is the user wants to search from his watchlist or for a new one but only he has any saved movies or series
                - if the user answer a genre, you filter the list and show the movies or series that match the genre
                - if the user answer a movie or series title, you show the movie or series that match the title
                - if the user answers with a "feeling" the agent infers what is the right genre to match the user's mood
                - filter by multicriteria like "I want a commedy from the 90s with less than 2 hours"
                - if the users says something like "surprise me" the agent picks a random movie or series from the list
                - If after a suggestion, a user says something like "save this to see at another moment" the agent will store on a memory called "watch list"
                - If the user says something like "I don't like horror movies" the agent will store on a memory called "disliked genres"`,
	tools: [isListUpdated, getMediaList, download_media_list, manage_watchlist],
});
