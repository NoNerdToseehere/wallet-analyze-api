### most basic functionality first 

# probably best is to create functionality to get all information put it in a dict and then l


### here we only fetch data


from dotenv import load_dotenv
import os, aiohttp, asyncio



## here we load environment variables which are hidden to they can be used
load_dotenv()
etherscan_api = os.getenv('API_ETHERSCAN')
base_url_etherscan_v2 = "https://api.etherscan.io/v2/api"

class etherscan_raw_data:
    def __init__(self, chainid='1'):
        self.api = etherscan_api
        self.baseurl = base_url_etherscan_v2
        self.chainid = chainid
        self.session = None
        pass

    async def _get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session
    
    async def close(self):
        if self.session:
            await self.session.close()
        pass


    async def get_tx_lists_single_address(self, address):
        """ here we get all normal, internal, token transfers and combine them"""
        session = await self._get_session()
        params_tokentx = {
    'apikey': self.api,
    'chainid': self.chainid,
    'module': 'account',
    'action': 'tokentx',
    'address': address,
    'startblock': '0',
    'endblock': '99999999',
    'offset': '10000',
    'page': '1',
    'sort': 'desc',
}
        paramsnormal = {
    'apikey': self.api,
    'chainid': self.chainid,
    'module': 'account',
    'action': 'txlist',
    'address': address,
    'startblock': '0',
    'endblock': '99999999',
    'page': '1',
    'offset': '10000',
    'sort': 'desc',
}
        params_internal = {
    'apikey': self.api,
    'chainid': self.chainid,
    'module': 'account',
    'action': 'txlistinternal',
    'address': address,
    'startblock': '0',
    'endblock': '99999999',
    'page': '1',
    'offset': '10000',
    'sort': 'desc',
}

        async with session.get(self.baseurl, params=params_tokentx) as response:
            tokentxlist = await response.json()
        await asyncio.sleep(2)
        async with session.get(self.baseurl, params=paramsnormal) as response2:
            normaltxlist = await response2.json()
            print(normaltxlist)
        await asyncio.sleep(2)
        async with session.get(self.baseurl, params=params_internal) as response3:
            internaltxlist = await response3.json()
            print(internaltxlist)
        await asyncio.sleep(2)

        return {
    'token': tokentxlist,
    'normal': normaltxlist,
    'internal': internaltxlist
}

    # we are creating async
    # first function will be just getting the wallet balance
    async def get_balance_single(self, address):
        """here we getting raw data for single request of wallet address
        the output is a json dict: {'status': '1', 'message': 'OK', 'result': '1915335882892884'}
        """
        session = await self._get_session()
        params = {
    'apikey': self.api,
    'chainid': self.chainid,
    'module': 'account',
    'action': 'balance',
    'address': address,
    'tag': 'latest',
}
        async with session.get(self.baseurl, params=params) as response:
            print(response.status)
            result = await response.json()
            print(result)

        return 'done all'



async def main(address):
        eth = etherscan_raw_data()
        balance = await eth.get_balance_single(address)
        tx = await eth.get_tx_lists_single_address(address)
        print("\n\n\n\n")
        print(tx)

        
        await eth.close() 
        pass

if __name__ == "__main__":
    # Pass an address to test
    test_address = input("Enter wallet address: ")
    asyncio.run(main(test_address))