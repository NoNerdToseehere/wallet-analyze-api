import os, datetime


### input will be a list of dicts with information about the transaction
def analyze_top_counterparties(allthreelists, address):
    """looping through ALL transactions and counting top counterparties"""
    ### first we have to get the result: then we have the list
    # get the list of transactions

    ### here we get all lists seperate
    normal = allthreelists['normal']['result']
    token = allthreelists['token']['result']
    internal = allthreelists['internal']['result']

    total = normal + token + internal
    
    
    my_address = address.lower()
    information_dict = {}
    # now we need to loop through the list of dicts and count the address
    for transaction in total:
        # print(transaction)
        txfromaddress = transaction['from'].lower()
        txtoaddress = transaction['to'].lower()


        if txfromaddress == my_address:
            # I'm sending, counterparty is the receiver
            Counterparty_wallet_address = txtoaddress
            ## setdefault(key, default_valuvue)
            information_dict.setdefault(Counterparty_wallet_address, {
        'sent_to_count': 0,      
        'sent_to_value': 0,
        'received_from_count': 0,  
        'received_from_value': 0,
        'total_interactions': 0  
    })
            information_dict[Counterparty_wallet_address]['sent_to_count'] += 1
            information_dict[Counterparty_wallet_address]['total_interactions'] += 1
            if 'contractAddress' not in transaction or transaction['contractAddress'] == '':
                 information_dict[Counterparty_wallet_address]['sent_to_value'] += int(transaction['value'])

        elif txtoaddress == my_address:
            # I'm receiving, counterparty is the sender
            Counterparty_wallet_address = txfromaddress
            information_dict.setdefault(Counterparty_wallet_address, {
        'sent_to_count': 0,     
        'sent_to_value': 0,
        'received_from_count': 0,  
        'received_from_value': 0,
        'total_interactions': 0
    }
)
            # Update counterparty's 'received_from' fields
            information_dict[Counterparty_wallet_address]['received_from_count'] += 1
            information_dict[Counterparty_wallet_address]['total_interactions'] += 1
            # doing this cause tokens cannot be used for this
            if 'contractAddress' not in transaction or transaction['contractAddress'] == '':
                information_dict[Counterparty_wallet_address]['received_from_value'] += int(transaction['value'])

        else:
            print('this shouldnt happen, there is a wrong transaction in the list')
            continue


    sorted_list_countinteractions = sorted(information_dict.items(), key=lambda x: x[1]['total_interactions'], reverse=True)
    print(sorted_list_countinteractions)

# returning the sorted tuple based on interactions
    return sorted_list_countinteractions
    

def get_timestamp(alltx):
    return alltx['timeStamp']


def first_transaction(allthreelists, address):
    """getting first transasction (returning timestamp)"""
    normal = allthreelists['normal']['result']
    token = allthreelists['token']['result']
    internal = allthreelists['internal']['result']
    total = normal + token + internal
    first = min(total, key=get_timestamp) 
    # first = min(total, key=lambda alltx: alltx['timeStamp'])  # lambdafied
    # timestamp = first['timeStamp']
    # fromtx = first['from']
    # totx = first['to']
    # hashtx = first['hash']
    # {address: {'timestamp': timestamp, 'fromtx':fromtx, 'totx':totx, 'hashtx': hashtx}}

    return first

def last_transaction(allthreelists, address):
    """last transaction (returning timestamp)"""
    normal = allthreelists['normal']['result']
    token = allthreelists['token']['result']
    internal = allthreelists['internal']['result']
    total = normal + token + internal
    last = max(total, key=get_timestamp)

    ## here decide which info we going to send
    # timestamp = last['timeStamp']
    # fromtx = last['from']
    # totx = last['to']
    # hashtx = last['hash'

    return last

def timestamp_to_date(timestamp):
    """timestamp returning date format"""
    ### first calculate date + time
    date_time = datetime.datetime.fromtimestamp(timestamp)
    #secondly calculate how many days ago 
    current_timestamp = int(datetime.datetime.now().timestamp())
    difference_timestamp = current_timestamp - timestamp
    days_ago = divmod(difference_timestamp, 86400)[0]
    timestamp_date_info = {
        "result": {
            "days_ago": '0',
            "datetimestring": "empty",
        }
    }
    timestamp_date_info['result']['days_ago'] = days_ago
    timestamp_date_info['result']['datetimestring'] = date_time.strftime("%a %d %b %T %Y")

    return timestamp_date_info








def calculate_flow_metrics(allthreelists, address):
    """Calculate total and largest inflow/outflow, tokens exldued"""
    normal = allthreelists['normal']['result']
    internal = allthreelists['internal']['result']
    total = normal + internal
    
    my_address = address.lower()
    
    total_inflow = 0
    total_outflow = 0
    largest_inflow_tx = None
    largest_outflow_tx = None
    
    for tx in total:
        value = int(tx['value'])
        
        if tx['to'].lower() == my_address:
            # Receiving
            total_inflow += value
            if largest_inflow_tx is None or value > int(largest_inflow_tx['value']):
                largest_inflow_tx = tx
                
        elif tx['from'].lower() == my_address:
            # Sending
            total_outflow += value
            if largest_outflow_tx is None or value > int(largest_outflow_tx['value']):
                largest_outflow_tx = tx
    
    return {
        'total_inflow': total_inflow,
        'total_outflow': total_outflow,
        'largest_inflow': largest_inflow_tx,
        'largest_outflow': largest_outflow_tx
    }

def extract_portfolio_data(zapper_response):
    """Extract portfolio balances from Zapper GraphQL response"""
    
    portfolio = zapper_response['data']['portfolioV2']
    
    # Total token balance USD
    total_tokens_usd = portfolio['tokenBalances']['totalBalanceUSD']
    
    # Total app balance USD
    total_apps_usd = portfolio['appBalances']['totalBalanceUSD']
    
    # Individual tokens (from edges/nodes)
    tokens = []
    for edge in portfolio['tokenBalances']['byToken']['edges']:
        token = edge['node']
        tokens.append({
            'symbol': token['symbol'],
            'name': token['name'],
            'balance': token['balance'],
            'balance_usd': token['balanceUSD'],
            'price': token['price']
        })
    
    return {
        'total_tokens_usd': total_tokens_usd,
        'total_apps_usd': total_apps_usd,
        'total_portfolio_usd': total_tokens_usd + total_apps_usd,
        'tokens': tokens
    }







# print(extract_portfolio_data(zapperdata))
# print(calculate_flow_metrics(input, '0x5e890ecc20d8469b4119c89d94794aefa7b50ebb'))
# print(timestamp_to_date(1765800119))
# analyze_top_counterparties(input)
# last_transaction(input)
# first_transaction(input)


