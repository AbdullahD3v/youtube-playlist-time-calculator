# YouTube Playlist Time Calculator

A Python command-line tool that calculates the total duration of a YouTube playlist, with support for custom video ranges and playback speeds.

## Features

- Calculates and displays total playlist duration in a clean, readable format.
- Retrieves playlist information, including its title.
- Supports playlists of any length using pagination.
- Allows users to calculate the duration of a custom video range.
- Calculates adjusted viewing time at a custom playback speed.

## Requirements

- Python 3 (tested on 3.14.3)
- A YouTube Data API v3 API key

## Installation

1. Clone or download this repository.
2. Install the required Python packages:

```bash
pip install -r requirements.txt
```

## API Key Setup

This project uses the YouTube Data API v3.

1. Create an API key through the Google Cloud Console.
2. Enable the YouTube Data API v3 for your Google Cloud project.
3. Set your API key as an environment variable named `YOUTUBE_API_KEY`.

**Windows PowerShell:**

```powershell
$env:YOUTUBE_API_KEY="YOUR_API_KEY"
```

**macOS / Linux:**

```bash
export YOUTUBE_API_KEY="YOUR_API_KEY"
```

Replace `YOUR_API_KEY` with your actual API key.

Do not publish your API key or commit it to the repository.

## Usage

Run the program:

```bash
python main.py
```

Follow the prompts to enter a YouTube playlist URL and select the calculation options.

## About

This project was built in Python as a practical exercise in working with APIs, handling JSON responses, pagination, and user input.
