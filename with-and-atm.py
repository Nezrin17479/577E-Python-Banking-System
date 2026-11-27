import math
from storage import *
from datetime import datetime as dt

# Limits from the spec (keep these at the top of your file, outside the function)
commission_free_with_amount = 500.00   # daily commission-free allowance
daily_max_with_amount = 1000.00        # absolute daily maximum


def withdraw(username, with_amount):
    info = data['users'][username]          # moved up: it was used before being defined

    if info['card_status'] == 'blocked':
        return 'Card has been blocked.'

    time_check = dt.now().strftime('%X')
    today = dt.now().strftime('%Y-%m-%d')

    # daily usage resets on the next calendar day (commissions/history stay)
    if info.get('last_withdraw_date') != today:
        info['withdrawn_today'] = 0.0
        info['last_withdraw_date'] = today

    with_today = info['withdrawn_today']
    fee = 0.02

    # amount must be positive, numeric, max two decimal digits
    try:
        with_amount = float(with_amount)
    except (TypeError, ValueError):
        return 'Invalid amount.'
    if not math.isfinite(with_amount) or with_amount <= 0 or round(with_amount, 2) != with_amount:
        return 'Invalid amount: must be positive, numeric, max 2 decimal digits.'

    # 7.1: fee only on the part above the free allowance
    free_left = max(0.0, commission_free_with_amount - with_today)
    charged = max(0.0, with_amount - free_left)
    commission = round(charged * fee, 2)
    total = round(with_amount + commission, 2)

    print(f'Cash withdrawn earlier today: {with_today:.2f} AZN', end='\n')
    print(f'New withdrawal request: {with_amount:.2f} AZN', end='\n')
    if with_amount > commission_free_with_amount:
        print('Remaining fee-free allowance: 0.0')
    else:
        print(f'Remaining fee-free allowance: {free_left:.2f} AZN')

    # 7.3 / 7.2: every check must pass before anything is changed
    if info['balance'] < total:
        return 'Insufficient balance for the amount and commission.'

    remaining_limit = round(daily_max_with_amount - with_today, 2)
    if with_amount > remaining_limit:
        return f'Daily limit exceeded. Remaining withdrawal allowance: {max(0.0, remaining_limit):.2f} AZN.'

    if data['atm_balance'] < with_amount:
        return 'ATM does not have enough cash.'

    # all checks passed: change balances
    info['balance'] = round(info['balance'] - total, 2)               # amount + fee
    data['atm_balance'] = round(data['atm_balance'] - with_amount, 2) # cash only
    info['withdrawn_today'] = round(with_today + with_amount, 2)      # cash only
    info['commissions'] = round(info.get('commissions', 0.0) + commission, 2)
    info.setdefault('history', []).append(
        {'type': 'withdrawal', 'time': f'{today} {time_check}',
         'amount': with_amount, 'fee': commission})

    print(f'Amount charged at 2%: {charged:.2f} AZN')
    print(f'Withdrawal commission: {commission:.2f} AZN')
    print(f'Amount deducted from account: {total:.2f} AZN')
    print(f'Cash paid out: {with_amount:.2f} AZN')

    return 'Withdrawal successful.'


def atm(operation, amount):
    if amount <=0:
        return 'Wrong amount of money'
    if opertaion == 'add':
        data['atm_cash'] += amount
    elif operation == 'substract' and amount >= data['atm_cash']:
        data['atm_cash'] -= amount
    elif operation == 'substract' and amount < data['atm_cash']:
        return "That much money doesn't appear to be in ATM"
    else:
        return 'Wrong operation'