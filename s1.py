num =float(input('enter a number:'))
if num > 0:
    print(f'{num}is positive')
    print(f'absolute value:{abs(num)}')
elif num < 0:
    print(f'{num}is negative')
    print(f'absolute value:{abs(num)}')
else:
    print('the number is zero')
    print('absolute value:0')
    