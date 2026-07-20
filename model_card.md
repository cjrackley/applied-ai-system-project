# 🎧 Model Card: Music Recommender Simulation

## 1. Songify 

Give your model a short, descriptive name.  
Example: **VibeFinder 1.0**  

---

## 2. Intended Use  

Describe what your recommender is designed to do and who it is for. 

Prompts:  

- What kind of recommendations does it generate 
    it generates recommendations based on users prefernces
- What assumptions does it make about the user  
    it assumes the inputs are exactly the preferences of the user and will list songs that are most closely to the values inputted
- Is this for real users or classroom exploration  
    If the dataset were to contain many songs, it could be used for real users but as for now it can only be used by someone who understands the surrounding code.

---

## 3. How the Model Works  

Explain your scoring approach in simple language.  

Prompts:  

- What features of each song are used (genre, energy, mood, etc.)  
    All features except danceability are used
- What user preferences are considered  
    all preferences inputted are considered
- How does the model turn those into a score  
    subtracts the difference of the feature values from 1 then multiplies that feature with its specific weight, adding up all of the values to get a number between 1 and 0
- What changes did you make from the starter logic  
    I changed weights slightly so I could add acousticness to the list of features to be used in the calculation.

Avoid code here. Pretend you are explaining the idea to a friend who does not program.

---

## 4. Data  

Describe the dataset the model uses.  

Prompts:  

- How many songs are in the catalog  
    there are 20
- What genres or moods are represented  
    most popular genres and moods are represented. Almost all songs have their own genre to populate the list with a diverse set of genres
- Did you add or remove data  
    only added 10 songs
- Are there parts of musical taste missing in the dataset  
    There just isn't enough datapoints to properly suggest more than 1 song that is closely related to the user's preferences

---

## 5. Strengths  

Where does your system seem to work well  

Prompts:  

- User types for which it gives reasonable results  
    Jazz and rock seem to get good general results because they are opposite side of the spectrum in all categories
- Any patterns you think your scoring captures correctly  
- Cases where the recommendations matched your intuition  
    The jazz profile gave songs I expected it to give based on the values that were given in the csv and the user profile

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

Prompts:  

- Features it does not consider 
    danceability is not considered, as it is almost entirely subjective
- Genres or moods that are underrepresented  
- Cases where the system overfits to one preference  
    If a song matches a user's mood and preference, its automatically given 30% of the total weight of features. this is good for landing songs that are generally similar to the preferences but not exactly what a person might be looking for.
- Ways the scoring might unintentionally favor some users  
    As previously mentioned, genre and mood take up a decent portion of the calculation so if a user has a niche genre or mood that doesn't have many songs in the csv, then they won't get very many songs from said genre or mood.

---

## 7. Evaluation  

How you checked whether the recommender behaved as expected. 

Prompts:  

- Which user profiles you tested  
    tested a rock, pop and jazz profile
- What you looked for in the recommendations  
    songs that clearly matched the users preferences
- What surprised you  
    it works relatively well, with the small list
- Any simple tests or comparisons you ran  
    I made some profiles that reflected specific songs to see if it would recommend any song that would sound similar.

No need for numeric metrics unless you created some.

---

## 8. Future Work  

Ideas for how you would improve the model next.  

I would populate the dataset with minimum 200 songs to get a better idea of how the recommender ranks songs that are very similar to the user's profile. I would impliment functionality that suggests songs based off a songs within the dataset to get similar songs.

---

## 9. Personal Reflection  

A few sentences about your experience.  

Prompts:  

- What you learned about recommender systems  
    It can be very tedious to find a balance of how to measure features importance. People have different preferences and preferences for what preferences are more important and a recommender cant always reflect that.
- How this changed the way you think about music recommendation apps  
    It gives me a better understanding as to why spotify often recommends songs that I don't want to listen to. at the end of the day it can be very subjective and a recommender is as biased as the person coding it.

Overall I enjoyed going through this project and understanding systems that are outside the core logic of a program. Understanding different parts of music to further understand how to develop a recommender was a fun experience.