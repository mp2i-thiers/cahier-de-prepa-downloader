# Cahier de Prepa Downloader

A simple and efficient Python script to automatically back up all documents and folders from a "Cahier de Prépa" website.

The code isn't particularly nice or elegant, but it works.

## Features

- Logs in directly using your browser cookies. This is easier to implement and means you don't have to remember or type your password.
- Automatically skips files that have already been downloaded to save time and bandwidth.
- Automatically sets the modification dates of the downloaded files to match their original upload date.

## Requirements

This script requires Python 3 and the `httpx` library.

You can install it using pip: `pip install httpx`

## Configuration & Usage

All configurations are done directly at the top of the python script. Open the file and modify the following variables:

1. `ENDPOINT`: The base URL of your Cahier de Prépa instance.
2. `COOKIES`: Your session cookies. You can find these by opening your browser's Developer Tools (F12).
3. `OUTPUT_FOLDER`: The local directory where you want the backup to be saved.

Once configured, simply run it: `python main.py`

*Note*: The script sanitizes file paths for Linux. Windows compatibility isn't guaranteed.
