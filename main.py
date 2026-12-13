# Group 1: Standard library imports
import math
import os
import re
import sys

# Group 2: Third-party package imports
import isodate
import requests


# Function to handle errors
def handle_errors(status, context):
    if status != 200:
        print(f"\nError: {status}\nError while fetching {context}.")
        sys.exit(1)

# Function to print raw exception details and exit the program
def exit_with_exception(exception):
    print("\n--- RAW EXCEPTION DUMP ---")
    print(exception)
    print("--------------------------")
    sys.exit(1)

# Function to ask user for playlist URL and extract playlist ID
def get_playlist_id():
    while True:
        input_url = input("Enter YouTube playlist URL: ").strip()

        if not input_url:
            print("\nNo URL provided.")
            continue

        matches = re.search(r"list=([A-Za-z0-9_-]+)", input_url)

        if not matches:
            print("\nInvalid URL. Try again with a valid URL")
            continue

        playlist_id = matches.group(1)

        break

    return playlist_id

# Function to ask user if they want to select a custom video range
def should_apply_video_range(number_of_videos):
    print(f"\nThe playlist has {number_of_videos} videos.")

    while True:
        choice = input("Do you want to select a custom video range? (y/n) ").strip().lower()

        if choice != "y" and choice != "n":
            print("\nInvalid response.")
            print("Enter 'y' to select a custom video range")
            print("Enter 'n' to fetch entire playlist")
        else:
            break
    return choice

# Function to get start or end video numbers for a custom range
def get_start_or_end(limit_type, number_of_videos):
    while True:
        try:
            limit = int(input(f"{limit_type.capitalize()}: ").strip())

        except ValueError:
            print(f"\nInvalid response.")
            print("Enter a positive integer")
            continue

        if limit < 1:
            print(f"\nInvalid response.")
            print("Enter a value greater than or equal to 1")
            continue

        if limit > number_of_videos:
            print(f"\nInvalid response.")
            print(f"Enter a value less than or equal to the total number of videos: {number_of_videos}")
            continue
        
        return limit

# Function to get start and end video numbers for a custom range
def get_full_range(number_of_videos):
    while True:
        start = get_start_or_end("starting video number", number_of_videos)
        end = get_start_or_end("ending video number", number_of_videos)
        print(f"\nRange: {start}-{end}")
        if start > end:
            print("\nInvalid range.")
            print("Starting video number cannot be greater than ending video number.")
            print("Try again with a valid range")
        else:
            break

    return start, end

# Function to ask user if they want to select a custom speed
def should_apply_custom_speed(): 
    while True:
        choice = input("\nDo you want to select a custom speed? (y/n) ").strip().lower()

        if choice != "y" and choice != "n":
            print("\nInvalid response.")
            print("Enter 'y' to select custom speed (normal speed will still be included)")
            print("Enter 'n' to proceed with normal speed only (1x)")
        else:
            break

    return choice

# Function to get custom speed from user
def get_custom_speed():
    while True:
        custom_speed = input("Enter custom speed (e.g., 1.5 for 1.5x speed) [Max 2 digits before and 2 after decimal]: ").strip()
        clean_numbers = custom_speed.replace(".", "")

        if not clean_numbers.isdigit():
            print("\nInvalid response.")
            print("Enter a valid number for custom speed")
            continue

        if custom_speed.count(".") > 1:
            print("\nInvalid response.")
            print("A speed can only have one decimal point.")
            continue

        if float(custom_speed) <= 0:
            print("\nInvalid response.")
            print("Enter a positive number for custom speed")
            continue

        if custom_speed.startswith(".") or custom_speed.endswith("."):
            print("\nInvalid response.")
            print("A speed cannot start or end with a decimal point.")
            continue

        if "." in custom_speed:
            integer_part, decimal_part = custom_speed.split(".")
            if len(integer_part) > 2 or len(decimal_part) > 2:
                print("\nInvalid response.")
                print("Enter a valid number with up to 2 digits before and 2 digits after the decimal point.")
                continue
            
        elif len(custom_speed) > 2:
            print("\nInvalid response.")
            print("Enter a valid number with up to 2 digits before the decimal point.")
            continue

        break

    return float(custom_speed)

# Function to fetch playlist title from YouTube API
def fetch_playlist_title(playlist_id, api_key):
    print("\nFetching playlist details...") # to inform the user
    API_endpoint = "https://www.googleapis.com/youtube/v3/playlists"

    playlists_params = {
        "part": "snippet",
        "id": playlist_id,
        "key": api_key
    }
    try:
        playlists_response = requests.get(API_endpoint, params=playlists_params, timeout=(3.05, 15))

    except requests.exceptions.Timeout as e:
        print("\nThe API took too long to respond while fetching playlist details. Please try again")
        exit_with_exception(e)

    except requests.exceptions.RequestException as e:
        print("Unable to complete the network request for playlist details. Please try again later")
        exit_with_exception(e)

    handle_errors(playlists_response.status_code, "playlist details")

    try:
        playlists_data = playlists_response.json()

    except Exception as e:
        print("\nError: Received an invalid response from YouTube API while fetching playlist details")
        exit_with_exception(e)

    if not playlists_data.get("items"):
        print("\nThe playlist is either private or does not exist.")
        sys.exit(1)

    playlist_title = playlists_data["items"][0]["snippet"]["title"]

    print("✅ Done fetching playlist details.")
    return playlist_title

# Function to fetch all video IDs from the playlist, handling pagination if necessary
def fetch_video_ids(playlist_id, api_key):
    print("\nFetching video list...") # to inform the user
    API_endpoint = "https://www.googleapis.com/youtube/v3/playlistItems"
    video_ids = [] # list to store video IDs from the playlist
    next_page_token = None # variable to handle pagination in API requests

    # Loop to fetch all videos in the playlist, handling pagination with nextPageToken
    while True:
        playlistItems_params = {
            "part": "snippet",
            "playlistId": playlist_id,
            "maxResults": 50,
            "key": api_key
        }

        if next_page_token:
            playlistItems_params["pageToken"] = next_page_token

        try:
            playlistItems_response = requests.get(API_endpoint, params=playlistItems_params, timeout=(3.05, 15))
        
        except requests.exceptions.Timeout as e:
            print("\nThe API took too long to respond while fetching video list. Please try again")
            exit_with_exception(e)

        except requests.exceptions.RequestException as e:
            print("\nError: Unable to complete the network request for video list. Please try again later")
            exit_with_exception(e)

        handle_errors(playlistItems_response.status_code, "video list")

        try:
            playlistItems_data = playlistItems_response.json()

        except Exception as e:
            print("\nError: Received an invalid response from YouTube API while fetching video list")
            exit_with_exception(e)

        if not playlistItems_data.get("items"):
            print("\nThe playlist is either empty, private or does not exist.")
            sys.exit(1)

        for item in playlistItems_data["items"]:
            video_ids.append(item["snippet"]["resourceId"]["videoId"])

        next_page_token = playlistItems_data.get("nextPageToken")

        if not next_page_token:
            break
    print("✅ Done fetching video list.")
    return video_ids

# Function to fetch video durations in seconds for a list of video IDs, handling pagination if necessary
def fetch_video_durations(video_ids, api_key):
    print("\nFetching video durations...") # to inform the user
    API_endpoint = "https://www.googleapis.com/youtube/v3/videos"
    
    total_duration_in_seconds = 0

    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i+50]

        videos_params = {
            "part": "contentDetails",
            "id": ",".join(batch),
            "key": api_key
        }

        try:
            videos_response = requests.get(API_endpoint, params=videos_params, timeout=(3.05, 15))
        
        except requests.exceptions.Timeout as e:
            print("\nThe API took too long to respond while fetching video durations. Please try again")
            exit_with_exception(e)

        except requests.exceptions.RequestException as e:
            print("\nError: Unable to complete the network request for video durations. Please try again later")
            exit_with_exception(e)

        handle_errors(videos_response.status_code, "video durations")

        try:
            videos_data = videos_response.json()
        
        except Exception as e:
                print("\nError: Received an invalid response from YouTube API while fetching video durations")
                exit_with_exception(e)

        for item in videos_data["items"]:
            video_duration_str = item["contentDetails"]["duration"]
            video_duration_timedelta = isodate.parse_duration(video_duration_str)
            total_duration_in_seconds += video_duration_timedelta.total_seconds()

    print("✅ Done fetching video durations.")
    return math.floor(total_duration_in_seconds + 0.5)

# Function to format duration in seconds into a human-readable string format of "X hrs, Y mins, Z secs"
def format_duration(total_seconds):
    duration_parts = {
        "hrs": int(total_seconds / 3600),
        "mins": int((total_seconds % 3600) / 60),
        "secs": int(total_seconds % 60)
    }

    return f"{duration_parts['hrs']} hrs, {duration_parts['mins']} mins, {duration_parts['secs']} secs"

# Entry point that runs the full program flow and displays final results
def main():
    print("🎬  YOUTUBE PLAYLIST TIME CALCULATOR\n")
    playlist_id = get_playlist_id() # get playlist ID from user input
    api_key = os.getenv("YOUTUBE_API_KEY") # get API key from environment variable

    # Check if API key is available, if not print error message and exit
    if not api_key:
        print("\nERROR: YouTube API key not found.")
        print("Please set it in environment variables as:")
        print("YOUTUBE_API_KEY")
        sys.exit(1)

    playlist_title = fetch_playlist_title(playlist_id, api_key) # fetch playlist title for display
    video_ids = fetch_video_ids(playlist_id, api_key) # fetch all video IDs from the playlist
    number_of_videos = len(video_ids)

    # Ask user if they want to select a custom video range, if yes get the start and end video numbers for the range and calculate the number of videos in the selected range
    if should_apply_video_range(number_of_videos) == "y":
        start, end = get_full_range(number_of_videos)
        videos_calculated = end - start + 1

        if start == end:
            range_for_display = "Video " + str(start)
        else:
            range_for_display = "Videos " + str(start) + "-" + str(end)

    else:
        start = 1
        end = number_of_videos
        videos_calculated = number_of_videos
        range_for_display = "Full Playlist"

    duration_at_normal_speed_secs = fetch_video_durations(video_ids[start-1:end], api_key) # fetch video durations
    duration_at_normal_speed_formatted = format_duration(duration_at_normal_speed_secs) # format total duration at normal speed for display
    
    average_video_duration = duration_at_normal_speed_secs / videos_calculated # calculate average video duration in seconds
    average_video_duration_formatted = format_duration(average_video_duration) # format average video duration for display

    # Ask user if they want to select a custom speed, if yes get the custom speed and calculate total duration at that speed
    if should_apply_custom_speed() == "y":
        custom_speed = get_custom_speed()

        duration_at_custom_speed = duration_at_normal_speed_secs / custom_speed # calculate total duration at custom speed in seconds
        duration_at_custom_speed_formatted = format_duration(duration_at_custom_speed) # format total duration at custom speed for display

        left_padding_for_colon_alignment = " "*(12 - len(str(custom_speed))) # calculate padding based on the length of custom speed to align the colons in the display
    else:
        custom_speed = None

    # Display the results in a formatted manner
    print()
    print("═"*60)
    print("🏁  PLAYLIST CALCULATION COMPLETE")
    print("═"*60)
    print(f"📂  Playlist Title: {playlist_title}")
    print("─"*60)
    if range_for_display != "Full Playlist":
        print("""⚠️   NOTICE: All statistics shown below are strictly
            calculated for the selected video range.""")
        print("─"*60)
    print(f"📦  Total Videos in Playlist       : {number_of_videos}")
    print(f"🔍  Selected Video Range           : {range_for_display}")
    print(f"🎬  Total Videos Calculated        : {videos_calculated}")
    print("─"*60)
    print(f"⏳  Total Duration at Normal Speed : {duration_at_normal_speed_formatted}")
    if custom_speed is not None:
            print(f"⏩  Total Duration at {custom_speed}x{left_padding_for_colon_alignment}: {duration_at_custom_speed_formatted}")
    print("─"*60)
    print(f"⏱️   Average Video Duration (at 1x) : {average_video_duration_formatted}")
    print("═"*60)


if __name__ == "__main__":
    main()