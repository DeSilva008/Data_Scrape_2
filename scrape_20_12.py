# pip install requests
import requests

url = 'https://www.tripadvisor.com/Profile/fr_d_ricf738'
apikey = 'ae8ae927c0f694bfbd8683df19574cf52d3c8ae6'
params = {
    'url': url,
    'apikey': apikey,
}
response = requests.get('https://api.zenrows.com/v1/', params=params)
print(response.text)