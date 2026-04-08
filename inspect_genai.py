import google.genai as genai
from google.genai import Client

client = Client()
print('client.chats type=', type(client.chats))
print('client.chats attrs=', [a for a in dir(client.chats) if not a.startswith('_')])
print('has create=', hasattr(client.chats, 'create'))
print('has create on class=', hasattr(type(client.chats), 'create'))
print('client attrs=', [a for a in dir(client) if not a.startswith('_')])
