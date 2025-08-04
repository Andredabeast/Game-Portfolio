import tkinter as tk


#maze defined as dictionary where each key is a position (x,y) and its value is
#another dictionary of valid movement directions.
import random

size = 15

def generate_maze(size):
    maze = {(x, y): {} for x in range(size) for y in range(size)}
    visited = set()

    def neighbors(cell):
        x, y = cell
        nbrs = []
        if x > 0:
            nbrs.append(("west", (x-1, y)))
        if x < size - 1:
            nbrs.append(("east", (x+1, y)))
        if y > 0:
            nbrs.append(("south", (x, y-1)))
        if y < size - 1:
            nbrs.append(("north", (x, y+1)))
        return nbrs

    def carve_path(cell):
        visited.add(cell)
        nbrs = neighbors(cell)
        random.shuffle(nbrs)  # Randomize directions for maze variation
        for direction, nxt in nbrs:
            if nxt not in visited:
                # Connect current cell to neighbor
                maze[cell][direction] = nxt
                # Connect neighbor back to current cell (opposite direction)
                opposite = {"north": "south", "south": "north", "east": "west", "west": "east"}
                maze[nxt][opposite[direction]] = cell

                carve_path(nxt)

    carve_path((0, 0))  # Start carving from top-left cell
    return maze

maze = generate_maze(size)

# Add random extra paths to create loops and dead ends
def add_loops(maze, size, num_extra_paths):
    directions = {
        "north": (0, 1),
        "south": (0, -1),
        "east": (1, 0),
        "west": (-1, 0)
    }
    opposite = {
        "north": "south",
        "south": "north",
        "east": "west",
        "west": "east"
    }

    added = 0
    attempts = 0
    while added < num_extra_paths and attempts < num_extra_paths * 5:
        x = random.randint(0, size - 1)
        y = random.randint(0, size - 1)
        direction, (dx, dy) = random.choice(list(directions.items()))
        nx, ny = x + dx, y + dy

        if 0 <= nx < size and 0 <= ny < size:
            pos = (x, y)
            new_pos = (nx, ny)

            # Only add connection if it's not already present
            if direction not in maze[pos]:
                maze[pos][direction] = new_pos
                maze[new_pos][opposite[direction]] = pos
                added += 1
        attempts += 1

# Call after generating the maze
add_loops(maze, size, num_extra_paths=100)




#code here commented out for updated code above(
    #(0, 0): {"east": (1,0)}, #can go east to 1,0 from 0,0
    #(1, 0): {"west": (0,0), "north":(1,1)}, #can go west or north from 1,0
    #(1, 1): {"south": (1,0), "east":(2,1)}, #can go south or east from 1,1
    #(2, 1): {"west": (1,1), "north":(2,2)}, #can go west or north from 2,1
    #(2, 2): {}, #finish position)


def check_door(from_pos, to_pos):
    #if path has already been cleared, doesn't ask again
    if (from_pos, to_pos) in cleared_doors or (to_pos, from_pos) in cleared_doors:
        return True
    #checks if door exists at position and asks the question
    if to_pos in doors:
        question = doors[to_pos]["question"]
        answer = doors[to_pos]["answer"]

        print("\n The door to this room is locked.")
        print("To pass, you must answer this question correctly")

        attempt = input(f" {question} ").strip().lower() #.strip().lower() cleans and normalizes user's answer for better matching

        if attempt == answer.lower():
            print("Correct! The door has been unlocked.")
            cleared_doors.add((from_pos, to_pos)) #marks path as clear
            return True
        else:
            print("Incorrect answer. The door stays locked.")
            return False
    return True #no door = enter

def draw_maze(canvas, player_pos, visited):
    canvas.delete("all") #clears everything on current canvas

    for y in range(size): #maze height in cells, 3 right now
        for x in range(size): #maze width in cells

            #calculate pixel coordinates for the current cell
            top_left_x = x * cell_size
            top_left_y = (size - 1 - y) * cell_size #flips y axis so (0,0) appears bottom left
            bottom_right_x = top_left_x + cell_size
            bottom_right_y = top_left_y + cell_size

            pos = (x, y) #coordinates of current cell

            #fill color based on cell status
            if pos == player_pos:
                color = "green"
            elif pos in visited:
                color = "blue"
            else:
                color = "white"

            #draw cell rectangle
            canvas.create_rectangle(
                top_left_x, top_left_y,
                bottom_right_x, bottom_right_y,
                fill=color, outline="black"
            )

            #if room has a door, draws a red box inside cell
            #if pos in doors:
                #canvas.create_rectangle(
                    #top_left_x + 10, top_left_y + 10,
                    #bottom_right_x - 10, bottom_right_y - 10,
                   # outline="red", width=2 (commented out temporarily)
                #)
def draw_dead_end_wall(canvas, position, direction):
    x, y = position
    top_left_x = x * cell_size
    top_left_y = (size - 1 - y) * cell_size
    bottom_right_x = top_left_x + cell_size
    bottom_right_y = top_left_y + cell_size

    wall_thickness = 4  # You can change this to make the red line thicker
    wall_color = "red"  # Change to "magenta" or "yellow" for visibility if needed

    if direction == "north":
        canvas.create_line(top_left_x, top_left_y, bottom_right_x, top_left_y,
                           fill=wall_color, width=wall_thickness)
    elif direction == "south":
        canvas.create_line(top_left_x, bottom_right_y, bottom_right_x, bottom_right_y,
                           fill=wall_color, width=wall_thickness)
    elif direction == "east":
        canvas.create_line(bottom_right_x, top_left_y, bottom_right_x, bottom_right_y,
                           fill=wall_color, width=wall_thickness)
    elif direction == "west":
        canvas.create_line(top_left_x, top_left_y, top_left_x, bottom_right_y,
                           fill=wall_color, width=wall_thickness)

    
#dictionary mapping position for door questions
# Sample pool of questions to randomly assign
sample_questions = [
    {"question": "What is 2 + 2?", "answer": "4"},
    {"question": "Tacocat, racecar, kayak, and rotator are all examples of what literary term? ", "answer": "Palindrome"},
    {"question": "Jenny has 9 apples. She gives 5 to her friend Tom. She eats 3 and throws 1 away. How many did she start with? Use numeral input", "answer": "9"},
    {"question": "A farmer has 22 sheep. All but 2 run away. How many does he still have? Use numeral input", "answer": "2"},
    {"question": "You're running a marathon and you pass the person in 2nd place while looking at the person in 5th place behind you. What place are you in now? Use numeral input", "answer": "2nd"},
    {"question": "Some months have 30 days, others have 31. How many have 28 days? Use numeral input", "answer": "12"},
    {"question": "Mount Everest was discovered to be the tallest mountain on Earth. What was the tallest mountain before it was discovered?", "answer": "Mount Everest"},
    {"question": "What comes next in this sequence? 2, 4, 8, 16, ?. Use numeral input", "answer": "32"},
    {"question": "What word is spelled incorrectly in every dictionary?", "answer": "incorrectly"},
    {"question": "If a plane crashes on the border between the U.S. and Canada, where are the survivors buried?", "answer": "Nowhere"},

]

doors = {}
num_doors = 100  # Adjust how many doors you want

while len(doors) < num_doors:
    x = random.randint(0, size - 1)
    y = random.randint(0, size - 1)
    pos = (x, y)

    # Avoid placing a door at the start or goal
    if pos == (0, 0) or pos == (size - 1, size - 1):
        continue

    # Avoid overwriting an existing door
    if pos in doors:
        continue

    doors[pos] = random.choice(sample_questions)


cleared_doors = set() #stores tuples like (from_x, from_y) or (to_x, to_y) in this instance, stores pair of positions that player has successfully moved through

#creates gui window
window = tk.Tk()
window.title("Maze")

canvas_size = 600
cell_size = 20

canvas = tk.Canvas(window, width=canvas_size, height=canvas_size)
canvas.pack()

#dict - A data type that stores key value pairs (in this case, keys are the coordinates
#values are directions that lead to other cooordinates

#starting point set (tuple, (x,y))
current_position = (0, 0)

visited = set() #tracks all visited positions
visited.add(current_position) #marks starting cell as visited

draw_maze(canvas, current_position, visited) #draws the initial maze view
window.update() #forces window to refresh and show canvas

#end point set
goal_position = (size-1, size-1)

#Welcome message for players
print("Welcome to the Kritical Maze!")
print("Your goal is to reach the end of this maze", goal_position)




#main game loop, while loop makes it run until player reaches goal

while current_position != goal_position:
    #show player's current location
    print("\nYou are at position", current_position)

    #show which ways player can go from current position
    available_moves = maze[current_position].keys() #.keys gives list of possible directions
    print("Available directions:", ", ".join(available_moves)) #.join turns list into readable string

    #ask player which way they want to move
    move = input("Which direction do you want to move? ").lower() #.lower() forces lowercase letter input to avoid case sensitivity mismatches

    #check if the direction player chooses is valid
    if move in maze[current_position]:
        next_position = maze[current_position][move] #updates player's current position if valid

#checks for door before moving
        if check_door(current_position, next_position):
            current_position = next_position
            visited.add(current_position)
            draw_maze(canvas, current_position, visited)
            window.update()
        else:
            print("You remain where you are", current_position)

    else:
        print("Oh no, that's a dead end!") #shows message to let player know the position they want to go is invalid
        draw_dead_end_wall(canvas, current_position, move) #draws red wall for dead ends
        canvas.update
        
print("\n Congratulations! You've reached the goal!") #only prints if player reaches goal so it is outside of main while loop
