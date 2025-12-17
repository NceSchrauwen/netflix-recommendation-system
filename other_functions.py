#Developed by: Nina Schrauwen
#Description: Functions to interact with other files within this project.
#Date: 20/05/2024

# Import the necessary libraries
import csv
import re
from collections import defaultdict

# Define the paths to the CSV and TXT files
CSV_FILE_PATH = 'genre_counts.csv'
ACHIEVEMENTS_FILE = 'completed_achievements.txt'

# Define global variables to store the genre counts and the completed achievements
global achievement_output

OVERRIDES = {
    "Stand-Up Comedy & Talk Shows": "Comedy",
    "Stand-Up Comedy": "Comedy",
    "Docuseries": "Documentary",
    "Science & Nature TV": "Documentary",   # or "Science & Nature" if you prefer
    "Faith & Spirituality": "Faith",
    "Music & Musicals": "Music",
    "Kids' TV": "Children & Family",
    "Children & Family Movies": "Children & Family",
    "Classic & Cult TV": "Classic",
}

# Function to strip the genres of "TV Shows" and returns a genre stripped of unnecessary content
def normalize_genre(raw: str) -> str:
    if not raw:
        return ""

    g = raw.strip()

    # Overrides first
    if g in OVERRIDES:
        return OVERRIDES[g]

    # Normalize obvious “TV ...” prefix
    if g.startswith("TV "):
        g = g[3:].strip()              # "TV Horror" -> "Horror"

    # Normalize obvious suffixes
    g = re.sub(r"\s+Movies$", "", g)   # "Horror Movies" -> "Horror"
    g = re.sub(r"\s+TV Shows$", "", g) # "Crime TV Shows" -> "Crime"
    g = g.strip()

    # Collapse double spaces just in case
    g = re.sub(r"\s{2,}", " ", g)

    return g

# Function to compare the selected title genre(s) with the normalized genre(s) for a more broad search
def get_normalized_genres(listed_in: str) -> set[str]:
    if not listed_in:
        return set()

    # Extract genre selected film and return the normalized genres
    raw_genres = listed_in.split(",")
    return {
        normalize_genre(g).lower()
        for g in raw_genres
        if g.strip()
    }

# Function to be able to read the genre counts from the CSV file
def read_genre_counts():
    # Define genre_counts as a dict containing int
    genre_counts = defaultdict(int)
    try:
        # Able to open and read the file
        with open(CSV_FILE_PATH, mode='r', newline='') as file:
            # Get a reader in order to read the CSV file
            reader = csv.reader(file)
            # Loop through the rows and if a row does not consist of 2 parts then continue to the next row
            for row in reader:
                if len(row) != 2:  # Skip rows that do not have exactly 2 values
                    continue
                # If a row does consist of 2 parts then that row is valid and can be broken down into genre and their count
                genre, count = row
                # Strip genre of any trailing whitespace and make sure the count is an integer
                genre_counts[genre.strip()] = int(count)

    # If the file does not exist handle this error gracefully
    except FileNotFoundError:
        pass
    return genre_counts

# Function to be able to write the genre counts to the CSV file
def write_genre_counts(genre_counts):
    try:
        # Able to open and write the file
        with open(CSV_FILE_PATH, mode='w', newline='') as file:
            # Get a writer in order to write to the CSV file
            writer = csv.writer(file)
            # Loop through the genre_counts and write those genre and their counts with the writer
            for genre, count in genre_counts.items():
                writer.writerow([genre, count])

    # If the file does not exist handle this error gracefully
    except FileNotFoundError:
        print(f"Error: The file '{CSV_FILE_PATH}' was not found.")

# Function to read the already completed achievements from the txt file
def read_completed_achievements():
    completed = set()
    try:
        with open(ACHIEVEMENTS_FILE, 'r') as file:
            for line in file:
                completed.add(line.strip())
    except FileNotFoundError:
        pass
    return completed

# Function to write any completed achievement(s) to the txt file
def write_completed_achievements(completed_achievements):
    with open(ACHIEVEMENTS_FILE, 'w') as file:
        for achievement in sorted(completed_achievements):
            file.write(f"{achievement}\n")

# Function to check if a new achievement can be unlocked or not
def check_achievement(genre_counts):
    achievements = {
        'Horror Fanatic': ('Horror', 3),
        'Comedy Lover': ('Comedy', 3),
        'Hopeless Romantic': ('Romantic', 3),
        'Classic Enthusiast': ('Classic', 3)
    }

    # Read the already completed achievements
    completed_achievements = read_completed_achievements()
    newly_unlocked = {}

    # Check if a new achievement is unlocked based on the required_count in the dict per genre
    for achievement, (genre, required_count) in achievements.items():
        current_count = genre_counts.get(genre, 0)

        # If the required_count is reached an achievement will be processed (if it's not already been achieved before)
        if current_count >= required_count:
            if achievement not in completed_achievements:
                # Add the new unlocked achievement
                newly_unlocked[achievement] = True
                completed_achievements.add(achievement)
                print(f'Congratulations! You unlocked "{achievement}"!')
            else:
                print(f'Achievement "{achievement}" already unlocked.')
        else:
            print(f'Not enough "{genre}" titles for "{achievement}". ({current_count}/{required_count})')

    # Write the new completed achievements to the txt file and update the genre counts
    write_completed_achievements(completed_achievements)
    write_genre_counts(genre_counts)

    return newly_unlocked


# Function to get the title object based on the show ID, will use the show_id based on the user input
# Then the genres will be counted and updated in the genre_counts.csv file
def get_show_id_title(netflix_titles, show_id):
    # Make sure the show id is an integer
    show_id = int(show_id)

    # Loop through the Netflix titles to find the title with the given show ID
    for title in netflix_titles:
        # Check if the show ID matches the given show ID, then return the title of the corresponding show ID
        if int(title.show_id) == show_id:
            print(f'Found show ID {show_id}')

            # Read genre counts
            genre_counts = read_genre_counts()
            # Convert genres into a list separating them by the comma
            genres = title.listed_in.split(",")

            # Loop through the genres
            for genre in genres:
                # Look if the genre at hand can be normalized at the hand of the normalize_genre function
                normalized_genre = normalize_genre(genre)
                # If so update the now normalized genre with one genre count
                genre_counts[normalized_genre] += 1

            # Write the current genre counts
            write_genre_counts(genre_counts)

            newly_unlocked = check_achievement(genre_counts)  # dict like {"Horror Fanatic": True}
            return title, newly_unlocked

    raise ValueError(f'Invalid show ID: {show_id}')

# To print the attributes of the sample or selected title
def print_title_attributes(title):
    if title is None:
        print("Error: Title is None.")
        return
    print("Title attributes:")
    print(f"Show ID: {title.show_id}")
    print(f"Type: {title.type}")
    print(f"Title: {title.title}")
    print(f"Listed In: {title.listed_in}")
    print(f"Review following criteria: ")
    print(f"Release Year: {title.release_year}")
    print(f'Country: {title.country}')
    print(f'Duration: {title.duration}')
    print(f'Age rating {title.rating}')
    print("-------------------------------------------------")

