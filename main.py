from time import sleep
from os import system, name
from random import randint
import questionset as qs
import sqlite3

connection = sqlite3.connect('mathGameDatabase.db')
cursor = connection.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS user(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT,
               points INTEGER,
               inventory TEXT)
               ''')

userName = 'NA'# input('Enter your username: ')
userData = (userName, 0, '')

cursor.execute('INSERT INTO user(name, points, inventory) VALUES (?, ?, ?)', userData)
connection.commit()
connection.close()
# store user data for saving
def clear():
    system('cls' if name == 'nt' else 'clear')

points = 0

class mathShop:
    global points

    def __init__(self):
        self.userPoints = points

        self.shopShelves = [
            {'good': 'x2 points', 'stock': randint(1, 12), 'price': 1875},
            {'good': 're-roll', 'stock': randint(1, 12), 'price': 2050},
            {'good': 'skip', 'stock': randint(1, 12), 'price': 3300},
            {'good': 'end round', 'stock': randint(1, 12), 'price': 7500}
        ]
        self.userInventory = {item['good']: 0 for item in self.shopShelves}

    def checkShop(self):
        print(f'\033[1mpoints: \033[0m {points:,}\n\t\t\033[1m--- Math Shop ---\033[0m')
        for indexShop, goodShop in enumerate(self.shopShelves):
            print(
                f'  [{indexShop}] {goodShop['good']}  —  {goodShop['price']:,} points    (stock: {goodShop['stock']})')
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
        global points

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
        if item['stock'] <= 0:
            print(f'Sorry, \'{item['good']}\' is out of stock.')
        elif points < item['price']:
            print(f'Not enough points. You have {points:,}, need {item['price']:,}.')
        else:
            points -= item['price']
            self.userPoints = points
            item['stock'] -= 1
            print(f'{item['good']} bought. Remaining points: {points:,}')
            self.userInventory[item['good']] += 1

        sleep(2)

    def showInventory(self):
        print('\n\033[1m--- Inventory ---\033[0m')
        if not any(self.userInventory.values()):
            print('\033[3mYour inventory is empty.\033[0m')
            return
        for good, stock in self.userInventory.items():
            print(f'* {good}: {stock}')
        print('')

    def useGood(self, good):
        if self.userInventory.get(good, 0) <= 0:
            return False
        self.userInventory[good] -= 1
        return True

def mathGame():
    global points
    userLevel, userBuyGood, gamesPlayed, gamesPlayedGross, difficultyMultiplier = '', '', 0, 0, 0
    shop = mathShop()
    doubleNextPoints = False

    while userLevel.lower() != 'end':
        correctQuestions = 0
        difficultyNames = [
            '[X] test',
            '[O] simple',
            '[O] easy',
            '[O] medium',
            '[O] hard',
            '[O] extreme',
            f'[O] bonus -> complete {gamesPlayed} / 1 game(s) to unlock',
            '[&] shop',
            '[#] end'
        ]

        print(f'\033[1mgames played:\033[0m {gamesPlayed} ({gamesPlayedGross})\n\033[1mpoints:\033[0m {points:,}')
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
            if gamesPlayed < 1:
                print('\033[1;3mNot enough games played.\033[0m')
                sleep(3)
                clear()
                continue

        if userLevel.lower() == 'end':
            break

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
                    if good == 'x2 points' and doubleNextPoints:
                        print('Double points is already active for your next correct answer.')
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
                        print(f'Question skipped.\n{correctQuestions}/{totalQuestions}')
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
                    if abs(answer) <= 64000:
                        points += pointsCalculate
                    else:
                        points += 64000
                        pointsCalculate = 64000

                    if doubleNextPoints:
                        print(f'Correct!\n{correctQuestions}/{totalQuestions}   +{pointsCalculate:,} points (x2)')
                        doubleNextPoints = False
                    else:
                        print(f'Correct!\n{correctQuestions}/{totalQuestions}   +{pointsCalculate:,} points')
                    sleep(1)
                else:
                    print(f'Wrong!\nAnswer: {answer:,}\n{correctQuestions}/{totalQuestions}')
                    sleep(1.5)
                break

            if roundEnded:
                break
        clear()
        roundMessage = 'round ended early!' if roundEnded else 'question set complete!'
        gamesPlayedGross += 1 if roundMessage == 'round ended early!' else 0
        gamesPlayed += 1 if roundMessage == 'question set complete!' else 0

        print(f'\033[1mpoints:\033[0m {points:,}\n\033[3m{roundMessage}\033[0m')
        sleep(2)
        clear()

if __name__ == '__main__':
    mathGame()
    clear()
    print('**END**')