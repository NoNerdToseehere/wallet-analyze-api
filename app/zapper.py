from dotenv import load_dotenv
import os, aiohttp, asyncio

load_dotenv()
ZAPPER_API = os.getenv('ZAPPER_API')


URL_ZAPPER = "https://public.zapper.xyz/graphql"

headers = {
    'Content-Type': 'application/json',
    'x-zapper-api-key': ZAPPER_API,
}



class zapper:
    def __init__(self):
        self.headers = headers
        self.session = None
        self.baseurl = URL_ZAPPER

    pass

    async def _get_session(self):
        if self.session is None:
            self.session = aiohttp.ClientSession()
        return self.session

    async def close(self):
        if self.session:
            await self.session.close()
        pass



    async def get_balances(self, address):
        """get tokenbalances, appbalances, native balances"""

        query = '''query TokenBalances($addresses: [Address!]!, $first: Int, $chainIds: [Int!]) {
  portfolioV2(addresses: $addresses, chainIds: $chainIds) {
    appBalances {
      totalBalanceUSD
    }
    tokenBalances {
      totalBalanceUSD
      byToken(first: $first) {
        totalCount
        edges {
          node {
            symbol
            tokenAddress
            balance
            imgUrlV2
            balanceUSD
            price
            name
          }
        }
      }
    }
  }
}'''

        json_req2 = {
            'query': query,
            'variables': {
                'addresses': [address],
                'first': 5,
            }
        }


       


        session = await self._get_session()
        async with session.post(self.baseurl, json=json_req2, headers=headers) as response:
            result = await response.json()

        return result




async def main(address):
        zap = zapper()
        balances = await zap.get_balances(address)
        return balances
        await zap.close() 
        pass

if __name__ == "__main__":
    # Pass an address to test
    test_address = input("Enter wallet address: ")
    asyncio.run(main(test_address))












#  json_request =  {
#     'query': 'query Portfolio($addresses: [Address!]!) { portfolioV2(addresses: $addresses)  { tokenBalances { totalBalanceUSD } appBalances { totalBalanceUSD }}}',
#     'variables': {
#         'addresses': [address]
        
#     }
# }