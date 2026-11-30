from random import randint, choice, uniform
import math

def difficulty(level):
    valueLower, valueUpper, lowerBound, upperBound, difficultyMultiplier =  0, 0, 0, 0, 1
    operatorList, fullExp, operatorUnique = [], '', ''

    if level.lower() == 'simple':
        difficultyMultiplier = .5
        operatorList = ['+', '-']
        valueLower, valueUpper = -20, 20
    elif level.lower() == 'easy':
        difficultyMultiplier = 1
        operatorList = ['+', '-', '*', '/', '%']
        valueLower, valueUpper = -40, 40
    elif level.lower() == 'medium':
        difficultyMultiplier = 1.3
        operatorList = ['+', '-', '*', '/', '^-1', '^(1/2)', '^2', '!', '%', 'abs', 'floor', 'ceil']
        valueLower, valueUpper = -75, 75
    elif level.lower() == 'hard':
        difficultyMultiplier = 1.5
        operatorList = ['+', '-', '*', '/', '^-1', '^(1/3)', '^(1/2)', '^2', '^3', '!', '%', 'log',
                        'sin', 'cos', 'tan', 'abs', 'floor', 'ceil']
        valueLower, valueUpper = -100, 100
    elif level.lower() == 'extreme':
        difficultyMultiplier = 2
        operatorList = ['+', '-', '*', '/', '^-1', '^(1/3)', '^(1/2)', '^2', '^3', '!', '%',
                        'log', 'ln', 'sin', 'cos', 'tan', 'cot', 'sec', 'csc', 'abs',
                        'floor', 'ceil', 'Γ', 'e', 'e^']
        valueLower, valueUpper = -250, 250
    elif level.lower() == 'bonus':
        operatorList = ['Σ', 'Π', 'f(x)']
        valueLower, valueUpper = -125, 125
    elif level.lower() == 'end':
        print('**END**')
        raise SystemExit
    elif level.lower() == 'test    ':
        raise NotImplementedError('difficulty \'test    \' is featureless.')
    else:
        raise NotImplementedError(f'\'{level}\' is an invalid difficulty.')

    answerType, randomHex, x = 0, 0, 0
    value1 = randint(valueLower, valueUpper)
    value2 = randint(valueLower, valueUpper)
    value3, value4 = 0, 0
    operator = choice(operatorList)

    def createSumArgument():
        lowerBound = randint(-30, 30)
        upperBound = lowerBound + randint(1, 15)
        bExp = f'+ {value2}' if value2 >= 0 else f'- {abs(value2)}'
        if value1 == 0:
            fullExp = f'{value2}'
        elif value1 == 1:
            fullExp = f'x {bExp}'
        elif value1 == -1:
            fullExp = f'-x {bExp}'
        else:
            fullExp = f'{value1}x {bExp}'
        return lowerBound, upperBound, fullExp

    def createProdArgument():
        value1, value2, lowerBound = randint(-10, 10), randint(-10, 10), randint(-30, 30)
        upperBound = lowerBound + randint(1, 15)
        bExp = f'+ {value2}' if value2 >= 0 else f'- {abs(value2)}'
        if value1 == 0:
            fullExp = f'{value2}'
        elif value1 == 1:
            fullExp = f'x {bExp}'
        elif value1 == -1:
            fullExp = f'-x {bExp}'
        else:
            fullExp = f'{value1}x {bExp}'
        return value1, value2, lowerBound, upperBound, fullExp

    def createCubicArgument():
        value1, value2 = randint(-25,25), randint(-25,25)
        value3, value4 = randint(-25,25), randint(-25,25)
        x = randint(valueLower, valueUpper)

        value2Exp = f'+ {value2}' if value2 >= 0 else f'- {abs(value2)}'
        if value1 == 0:
            fullAExp = f'x^3 {value2}'
        elif value1 == 1:
            fullAExp = f'x^3 {value2Exp}'
        elif value1 == -1:
            fullAExp = f'-x^3 {value2Exp}'
        else:
            fullAExp = f'x^3 {value2Exp}'

        value3Exp = f'+ {value3}' if value3 >= 0 else f'- {abs(value3)}'
        if value2 == 0:
            fullBExp = f'x^2 {value3}'
        elif value1 == 1:
            fullBExp = f'x^2 {value3Exp}'
        elif value1 == -1:
            fullBExp = f'-x^2 {value3Exp}'
        else:
            fullBExp = f'x^2 {value3Exp}'

        value4Exp = f'+ {value4}' if value4 >= 0 else f'- {abs(value4)}'
        if value3 == 0:
            fullCExp = f'x {value4}'
        elif value1 == 1:
            fullCExp = f'x {value4Exp}'
        elif value1 == -1:
            fullCExp = f'-x {value4Exp}'
        else:
            fullCExp = f'x {value4Exp}'

        fullExp = f'{value1}{fullAExp}{fullBExp}{fullCExp}'
        return value1, value2, value3, value4, x, fullExp

    match operator:
        case '+':
            answer = value1 + value2
        case '-':
            answer = value1 - value2
        case '*':
            answer = value1 * value2

            if level.lower() == 'easy':
                while answer > 400:
                    answer = value1 * value2
                    value1, value2 = randint(valueLower, valueUpper), randint(valueLower, valueUpper)
            elif level.lower() == 'medium':
                while answer > 3600:
                    answer = value1 * value2
                    value1, value2 = randint(valueLower, valueUpper), randint(valueLower, valueUpper)
        case '/':
            validAnswerDecimal = ()
            if level.lower() == 'easy':
                validAnswerDecimal = ('00', '25', '50', '75')
            elif level.lower() == 'medium':
                validAnswerDecimal = ('00', '10', '20', '25', '30', '40', '50', '60', '70', '75', '80', '90')

            while True:
                if value2 == 0:
                    value1, value2 = randint(valueLower, valueUpper), randint(valueLower, valueUpper)
                    continue

                answer = round(value1 / value2, 2)
                if not validAnswerDecimal or f'{answer:.2f}'[-2:] in validAnswerDecimal:
                    break

                value1, value2 = randint(valueLower, valueUpper), randint(valueLower, valueUpper)
        case '^-1':
            while value1 == 0:
                value1 = randint(valueLower, valueUpper)

            answer = round(value1 ** -1, 2)
            answerType = 1
        case '^(1/3)':
            value1 = abs(value1)
            answer = round(value1 ** (1 / 3), 2)
            answerType = 1
        case '^(1/2)':
            value1 = abs(value1)
            answer = round(value1 ** 0.5, 2)
            answerType = 1
        case '^2':
            answer = value1 ** 2
            answerType = 1
        case '^3':
            answer = value1 ** 3
            answerType = 1
        case '!':
            value1 = randint(0, 8)
            if level.lower() in ('hard', 'extreme'):
                value1 = randint(0, 16)

            answer = math.factorial(value1)
            answerType = 1
        case '%':
            value1 = randint(-10000, 10000)
            if level.lower() in ('medium', 'hard', 'extreme'):
                value1 = randint(-1000000, 1000000)

            answer = value1 / 100
            answerType = 1
        case 'log':
            value2 = abs(value2)
            answer = round(math.log10(value2), 2)
            answerType = 2
        case 'ln':
            value2 = abs(value2)
            answer = round(math.log(value2), 2)
            answerType = 2
        case 'sin':
            answer = round(math.sin(math.radians(value2)), 2)
            answerType = 2
        case 'cos':
            answer = round(math.cos(math.radians(value2)), 2)
            answerType = 2
        case 'tan':
            while value2 % 180 == 90:
                value2 = randint(valueLower, valueUpper)

            answer = round(math.tan(math.radians(value2)), 2)
            answerType = 2
        case 'cot':
            while value2 % 180 == 0:
                value2 = randint(valueLower, valueUpper)

            answer = round(math.cos(math.radians(value2)) / math.sin(math.radians(value2)), 2)
            answerType = 2
        case 'sec':
            while value2 % 180 == 90:
                value2 = randint(valueLower, valueUpper)

            answer = round(1 / math.cos(math.radians(value2)), 2)
            answerType = 2
        case 'csc':
            while value2 % 180 == 0:
                value2 = randint(valueLower, valueUpper)

            answer = round(1 / math.sin(math.radians(value2)), 2)
            answerType = 2
        case 'abs':
            answer = abs(value2)
            operatorUnique = '||'
            answerType = 3
        case 'floor':
            value2 = round(uniform(valueLower, valueUpper), 2)
            answer = math.floor(value2)
            operatorUnique = '⌊⌋'
            answerType = 3
        case 'ceil':
            value2 = round(uniform(valueLower, valueUpper), 2)
            answer = math.ceil(value2)
            operatorUnique = '⌈⌉'
            answerType = 3
        case 'Γ':
            value2 = randint(1, 17)
            answer = math.gamma(value2)
            answerType = 2
        case 'e':
            answer = round(math.e * value1, 2)
            answerType = 1
        case 'e^':
            if value2 > 20:
                value2 = randint(-5, 20)

            answer = round(math.exp(value2), 2)
            answerType = 2
        case 'Σ':
            lowerBound, upperBound, fullExp = createSumArgument()
            answer = sum((value1 * x) + value2 for x in range(lowerBound, upperBound + 1))
            answerType = 4
        case 'Π':
            value1, value2, lowerBound, upperBound, fullExp = createProdArgument()
            answer = 1
            answer *= math.prod((value1 * x) + value2 for x in range(lowerBound, upperBound + 1))
            answerType = 4
        case 'f(x)':
            value1, value2, value3, value4, x, fullExp = createCubicArgument()
            answer = (value1 * (x**3)) + (value2 * (x**2)) + (value3 * x) + value4
            operatorUnique = f'f({x})'
            answerType = 5
        case _:
            print(f'CRITICAL ERROR:\nMATH QUESTION NOT FOUND FOR {operator}.')
            operator = 'NA_operator_'
            answer = 0

    return (answer, answerType, value1, value2, value3, value4, x, operator, difficultyMultiplier,
            lowerBound, upperBound, fullExp, operatorUnique)