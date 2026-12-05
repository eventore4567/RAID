Anti-raid tester (use on your own test server)

1. Reset your bot token in the Discord Developer Portal (Bot > Reset Token).
2. Add the bot (needs Manage Server):
   https://discord.com/oauth2/authorize?client_id=1578907258203406366&scope=bot+applications.commands&permissions=3072
3. Run: python raid_test.py   (Python 3.10 or newer)
4. Enter the new token, server ID and channel ID.
5. In that channel: /start count:10 delay:0.5   and /stop   (admins only)
