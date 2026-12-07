from time import sleep
from os import system, name
from random import randint
from contextlib import closing
import questionset as qs
import sqlite3
import json
from pathlib import Path

DATABASE_PATH = Path(__file__).with_name('mathGameDatabase.db')
playerId, points, bonusUnlock, gamesPlayed, gamesPlayedEarly, userInventory = None, 0, False, 0, 0, {}

def loadUserData(username):
    global playerId, points, bonusUnlock, gamesPlayed, gamesPlayedEarly, userInventory

    with closing(sqlite3.connect(DATABASE_PATH)) as connection, connection:
        cursor = connection.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS user(
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       name TEXT,
                       points INTEGER,
                       inventory TEXT,
                       games_played INTEGER NOT NULL DEFAULT 0,
                       games_played_early INTEGER NOT NULL DEFAULT 0,
                       bonus_unlock BOOLEAN NOT NULL DEFAULT FALSE)
                       ''')

        columns = {column[1] for column in cursor.execute('PRAGMA table_info(user)')}
        if 'games_played' not in columns:
            cursor.execute('ALTER TABLE user ADD COLUMN games_played INTEGER NOT NULL DEFAULT 0')
        if 'games_played_early' not in columns:
            cursor.execute('ALTER TABLE user ADD COLUMN games_played_early INTEGER NOT NULL DEFAULT 0')
        if 'bonus_unlock' not in columns:
            cursor.execute('ALTER TABLE user ADD COLUMN bonus_unlock BOOLEAN NOT NULL DEFAULT FALSE')
        cursor.execute(
            'SELECT rowid, points, bonus_unlock, inventory, games_played, games_played_early FROM user '
            'WHERE name COLLATE NOCASE = ? ORDER BY rowid LIMIT 1',
            (username,)
        )
        savedData = cursor.fetchone()

        if savedData is None:
            cursor.execute(
                'INSERT INTO user(name, points, bonus_unlock, inventory, games_played, games_played_early) '
                'VALUES (?, ?, ?, ?, ?, ?)',
                (username, 0, False, '{}', 0, 0)
            )
            playerId = cursor.lastrowid
            points, bonusUnlock, gamesPlayed, gamesPlayedEarly, userInventory = 0, False, 0, 0, {}
        else:
            playerId, points, bonusColumn, inventoryData, gamesPlayed, gamesPlayedEarly = savedData
            points = points or 0
            gamesPlayed = gamesPlayed or 0
            gamesPlayedEarly = gamesPlayedEarly or 0
            bonusUnlock = bool(bonusColumn)
            try:
                userInventory = json.loads(inventoryData or '{}')
            except (TypeError, json.JSONDecodeError):
                userInventory = {}
            if not isinstance(userInventory, dict):
                userInventory = {}

        connection.commit()

def saveUserData(shop):
    with closing(sqlite3.connect(DATABASE_PATH)) as connection, connection:
        connection.execute(
            'UPDATE user SET points = ?, bonus_unlock = ?, inventory = ?, games_played = ?, games_played_early = ? WHERE rowid = ?',
            (points, bonusUnlock, json.dumps(shop.userInventory), gamesPlayed, gamesPlayedEarly, playerId)
        )

def clear():
    system('cls' if name == 'nt' else 'clear')

class mathShop:
    global points

    def __init__(self, inventory=None):
        self.userPoints = points

        self.shopShelves = [
            {'good': 'x2 points', 'stock': randint(4, 28), 'price': 1875},
            {'good': 're-roll', 'stock': randint(1, 12), 'price': 2050},
            {'good': 'skip', 'stock': randint(1, 12), 'price': 3300},
            {'good': 'end round', 'stock': randint(1, 12), 'price': 7500},
            {'good': 'full round x2 points', 'stock': randint(1,12), 'price': 11100},
            {'good': 'unlock bonus round','stock': 1, 'price': 15555}
        ]
        self.userInventory = {item['good']: 0 for item in self.shopShelves if  item['good'] != 'unlock bonus round'}
        for good, quantity in (inventory or {}).items():
            if good in self.userInventory:
                try:
                    self.userInventory[good] = max(0, int(quantity))
                except (TypeError, ValueError):
                    continue

    def checkShop(self):
        print(f'\033[1mpoints: \033[0m {points:,}\n\t\t\033[1m--- Math Shop ---\033[0m')
        for indexShop, goodShop in enumerate(self.shopShelves):
            print(
                f'  [{indexShop}] {goodShop['good']}  —  {goodShop['price']:,} points    (stock: {goodShop['stock']:,})')
        self.showInventory()

    def shopMenu(self):
        while True:
            clear()
            self.checkShop()
            selection = input('\nEnter an item number or item name to buy, or \'exit\' to return:   ').strip().lower()

            if selection == 'exit':
                clear()
                return

            self.buyGood(selection)

    def buyGood(self, selection):
        global points, bonusUnlock

        selectionText = str(selection).strip().lower()

        if isinstance(selection, int):
            index = selection
        else:
            if selectionText.isdigit():
                index = int(selectionText)
            else:
                index = next((i for i, item in enumerate(self.shopShelves) if item['good'].lower() == selectionText), None)

        if index is None or not 0 <= index < len(self.shopShelves):
            print('That shelf number or item name does not exist.')
            sleep(1)
            return

        item = self.shopShelves[index]
        if item['good'] == 'unlock bonus round' and bonusUnlock:
            print('You already own the bonus round.')
        elif item['stock'] <= 0:
            print(f'Sorry, \'{item['good']}\' is out of stock.')
        elif points < item['price']:
            print(f'Not enough points. You have {points:,}, need {item['price']:,}.')
        else:
            points -= item['price']
            self.userPoints = points
            item['stock'] -= 1
            print(f'{item['good']} bought. Remaining points: {points:,}')
            if item['good'] in (5, 'unlock bonus round'):
                bonusUnlock = True
            else:
                self.userInventory[item['good']] += 1
            saveUserData(self)
        sleep(2)

    def showInventory(self):
        print('\n\033[1m--- Inventory ---\033[0m')
        if not any(self.userInventory.values()):
            print('\033[3mYour inventory is empty.\033[0m')
            return
        for good, stock in self.userInventory.items():
            print(f'* {good}: {stock:,}')
        print('')

    def useGood(self, good):
        if self.userInventory.get(good, 0) <= 0:
            return False
        self.userInventory[good] -= 1
        return True

def mathGame(shop):
    global points, gamesPlayed, gamesPlayedEarly
    userLevel, difficultyMultiplier = '', 0
    doubleNextPoints, doubleRoundPoints = False, False

    while userLevel.lower() != 'end':
        correctQuestions = 0

        match bonusUnlock:
            case False:
                bonusText = f'complete {gamesPlayed:,} / 3 game(s) to unlock'
            case True:
                bonusText = 'round bought'
        
        difficultyNames = [
            '[X] test',
            '[O] simple',
            '[O] easy',
            '[O] medium',
            '[O] hard',
            '[O] extreme',
            f'[O] bonus -> {bonusText}',
            '[&] shop',
            '[#] end'
        ]

        print(f'\033[1mgames played:\033[0m {gamesPlayed:,} ({gamesPlayedEarly:,})\n\033[1mpoints:\033[0m {points:,}')
        shop.showInventory()
        print('')

        for name in difficultyNames:
            print(name)

        print('Select Difficulty:    ', end='')
        userLevel = input().strip()

        if userLevel.lower() == 'shop':
            shop.shopMenu()
            continue

        if userLevel.lower() == 'bonus':
            if not (gamesPlayed >= 3 or bonusUnlock):
                print('\033[1;3mNot enough games played.\033[0m')
                sleep(3)
                clear()
                continue

        if userLevel.lower() == 'end':
            break

        if userLevel.lower() not in ('test', 'simple', 'easy', 'medium', 'hard', 'extreme'):
            print(f'\'{userLevel}\' is an invalid difficulty.')
            sleep(3)
            clear()
            continue

        totalQuestions = int(input('How many questions would you like?    '))

        print('Answers with decimals will round to 2dp.')
        sleep(2)

        roundEnded = False
        while correctQuestions < totalQuestions:
            clear()

            (answer, answerType, value1, value2, value3, value4, x, operator, difficultyMultiplier,
             lowerBound, upperBound, fullExp, operatorUnique) = qs.difficulty(userLevel)

            # print(f'{answer:,}')

            print(f'\033[1mpoints:\033[0m {points:,}')
            if answerType == 5:
                questionPrompt = f'{operatorUnique} = {fullExp}    '
            elif answerType == 4:
                questionPrompt = f'{operator}({fullExp}) from x = {lowerBound} to {upperBound}  '
            elif answerType == 3:
                questionPrompt = f'{operatorUnique[0]}{value2}{operatorUnique[1]} = '
            elif answerType == 2:
                questionPrompt = f'{operator}({value2}) = '
            elif answerType == 1:
                questionPrompt = f'({value1}){operator} = '
            elif answerType == 0:
                questionPrompt = f'{value1} {operator} {value2} = '
            else:
                questionPrompt = f'{value1} {operator} {value2} = '

            def clearQuestionMessage():
                sleep(1)
                clear()
                print(f'\033[1mpoints:\033[0m {points:,}')

            while True:
                userAnswer = input(questionPrompt)
                normalizedAnswer = userAnswer.strip().lower()

                if normalizedAnswer in ('inventory', 'inv', 'check inventory', 'check'):
                    clear()
                    print(f'\033[1mpoints:\033[0m {points:,}')
                    shop.showInventory()
                    continue

                if normalizedAnswer.startswith('use '):
                    good = normalizedAnswer[4:].strip()
                    if good not in shop.userInventory:
                        print('That item does not exist. Check the inventory for available items.')
                        clearQuestionMessage()
                        continue
                    if  (good == 'x2 points' and doubleNextPoints) or (good == 'x2 points' and doubleRoundPoints):
                        print('Double points is already active for your next correct answer.')
                        clearQuestionMessage()
                        continue
                    if (good == 'full round x2 points' and doubleNextPoints) or (good == 'full round x2 points' and doubleRoundPoints):
                        print('Double points is already active for your current round.')
                        clearQuestionMessage()
                        continue
                    if not shop.useGood(good):
                        print(f'You do not have \'{good}\'.')
                        clearQuestionMessage()
                        continue
                    if good == 're-roll':
                        print('Question re-rolled.')
                        clearQuestionMessage()
                        break
                    if good == 'skip':
                        correctQuestions += 1
                        print(f'Question skipped.\n{correctQuestions:,}/{totalQuestions:,}')
                        clearQuestionMessage()
                        break
                    if good == 'end round':
                        roundEnded = True
                        print('Round ended.')
                        clearQuestionMessage()
                        break
                    if good == 'x2 points':
                        doubleNextPoints = True
                        print('Your next correct answer will earn double points.')
                        clearQuestionMessage()
                        continue
                    if good == 'full round x2 points':
                        doubleRoundPoints = True
                        print('Your current round will earn double points.')
                        clearQuestionMessage()
                        continue

                answerText = userAnswer.replace(',', '').replace(' ', '').strip()
                try:
                    if not answerText:
                        raise ValueError
                    if '.' not in answerText:
                        userAnswer = int(answerText)
                    else:
                        userAnswer = float(answerText)
                except ValueError:
                    print('Please enter a number or use an item.')
                    clearQuestionMessage()
                    continue

                if answer == float(answer):
                    userAnswer = float(userAnswer)
                if userAnswer == answer:
                    correctQuestions += 1

                    pointsCalculate = int((abs(answer) + 250) * difficultyMultiplier)
                    if doubleNextPoints:
                        pointsCalculate *= 2
                    if abs(answer) <= 65536:
                        points += pointsCalculate
                    else:
                        points += 65536
                        pointsCalculate = 65536

                    if doubleNextPoints:
                        print(f'Correct!\n{correctQuestions:,}/{totalQuestions:,}   +{pointsCalculate:,} points (x2)')
                        doubleNextPoints = False
                    else:
                        print(f'Correct!\n{correctQuestions:,}/{totalQuestions:,}   +{pointsCalculate:,} points')
                    sleep(1)
                else:
                    print(f'Wrong!\nAnswer: {answer:,}\n{correctQuestions:,}/{totalQuestions:,}')
                    sleep(1.5)
                break

            if roundEnded:
                break
        clear()
        roundMessage = 'round ended early!' if roundEnded else 'question set complete!'
        gamesPlayedEarly += 1 if roundMessage == 'round ended early!' else 0
        gamesPlayed += 1 if roundMessage == 'question set complete!' else 0
        saveUserData(shop)
        doubleRoundPoints = False

        print(f'\033[1mpoints:\033[0m {points:,}\n\033[3m{roundMessage}\033[0m')
        sleep(2)
        clear()

if __name__ == '__main__':
    userName = input('Enter your username:    ').strip()
    while not userName:
        userName = input('Username cannot be empty. Enter your username:    ').strip()

    loadUserData(userName)
    shop = mathShop(userInventory)
    try:
        mathGame(shop)
    finally:
        saveUserData(shop)
    clear()
    print('**END**')
