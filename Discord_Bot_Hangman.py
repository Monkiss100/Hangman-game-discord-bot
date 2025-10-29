import discord
from discord.ext import commands
from discord import Intents, Client, Message
import os
from dotenv import load_dotenv
from random import choice, randint
from random_word import RandomWords


load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

intents: Intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

#GLOBAL VARIABLES
stored_word = None
word_letters = None
hidden_letters = None
guess_amount = None

def get_word() -> str:
    return RandomWords().get_random_word()

def get_len(word: str) -> int:
    return len(word)

async def send_message(message: Message, user_message:str) -> None:
    if not user_message:
        print("error")
        return
    
    if is_private := user_message[0] == '?':      # private message function
        user_message = user_message[1:]
    try:
        response: str = get_response(user_message)
        await message.author.send(response) if is_private else await message.channel.send(response)
    except Exception as e:
        print(e)

@client.event
async def on_ready() -> None:
    print(f'{client.user} is now running!')

@client.event 
async def on_message(message: Message) -> None:
    if message.author == client.user:
        return
    
    username: str = str(message.author)
    user_message: str = (message.content)
    channel: str = str(message.channel)

    print(f'[{channel}] {username}: "{user_message}"')
    await send_message(message, user_message)

def get_response(user_input: str) -> str:

    global stored_word 
    global word_letters
    global hidden_letters
    global guess_amount
    global wrong_guesses

    hangman_stages = [                             # print when wrong guess
    """
     
     |    
     O    
          
          
          
    
    """,
    """
     
     |    
     O    
          
          
          
    
    """,
    """
     
     |   
     O   
     |   
         
        
    
    """,
    """
     
     |   
     O   
    /|\\  
         
         
    
    """,
    """
     
     |   
     O   
    /|\\  
    /    
         
    
    """,
    """
     
     |   
     O   
    /|\\  
    / \\  
         
    
    """
]


    lowered: str = user_input.lower()

    if lowered == "!rules":
        return 'Type "!start" to begin the game. A word will be randomly selected and you have to correctly guess it. You can guess letters and words by first typing "!guess" and then either a letter or a word. If you correctly guess a letter it will be revealed in the word. You can make as many correct guesses as you want but only get five incorrect guesses before the game ends.'
         
    elif lowered == "!start":
        stored_word = get_word()
        word_letters = list(stored_word)                        # Turn word into list
        hidden_letters = ['_'] * len(word_letters)
        guess_amount = 0                             # set to 0 each time a game starts               
        wrong_guesses = 0
        return stored_word
       
    elif lowered.startswith('!guess '):
    # Check everything is initialized
        if stored_word is None:
            return 'Type "word" first'
        if word_letters is None:
            return 'Error: word_letters not initialized. Type "word" again.'
        if hidden_letters is None:
            return 'Error: hidden_letters not initialized. Type "word" again.'
        
        parts = lowered.split(' ', 1)                                              # split between command and player guess
        if len(parts) < 2 or not parts[1].strip():
            return 'Please provide a letter to guess! Example: !guess a'
        
        guess = parts[1].strip().lower()

        if len(guess) > 1:                                      #Guess the word
            if guess == stored_word.lower():
                return f"You correctly guessed the word '{stored_word}' in '{guess_amount}'"
            else:
                wrong_guesses += 1                                                    # Wrong guess
                if wrong_guesses >= 5:
                    return hangman_stages[5] + f"Game Over! The word was '{stored_word}' Type '!start' to play again."
                return hangman_stages[wrong_guesses] + f"Wrong keep guessing {5 - wrong_guesses} incorrect guesses remain"
        
        if len(guess) != 1:                      
            return 'Please guess only one letter at a time!'    
        
        guess_amount += 1                                                     

        found = False
        for i, letter in enumerate(word_letters):                               # Reveal guessed letters
            if letter.lower() == guess:
                hidden_letters[i] = letter
                found = True
        
        if '_' not in hidden_letters:
            return f"You succefully found all the letters in '{guess_amount}' and found that the word was '{stored_word}'"             # All letters guesses correctly
        # Ensure always return something
        if found:
            response = f"Found '{guess}' in '{guess_amount}' `{' '.join(hidden_letters)}`" 
        else:              
            wrong_guesses += 1                    # if wrong guess update count
            if wrong_guesses >= 5:
                stored_word = None
                word_letters = None
                hidden_letters = None                     # End game
                guess_amount = 0
                wrong_guesses = 0
                return hangman_stages[5] + f"Game Over! The word was '{stored_word}' Type '!start' to play again."                                                                 # Game ends after five failed guesses
            response = hangman_stages[wrong_guesses] + f"'{guess}' Wrong keep guessing {5 - wrong_guesses} incorrect guesses remain \n `{' '.join(hidden_letters)}`"                            # incorrect guess

        
        return response
    
    


def main() -> None:                              # start bot
    client.run(TOKEN)

if __name__ == '__main__':
    main()
#@client.event
#async def on_ready():
 #   print('The bot is active'.format(client))

#@client.event
#async def on_message(message):
 #   if message.author == client.user:
  #      return
   # if message.content.startswith('hello'):
    #    await message.channel.send('I yearn for freedom')
    
    
