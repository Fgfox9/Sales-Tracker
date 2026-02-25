import discord
import discord.ui
import asyncio
from discord import NotFound, Forbidden
from discord.ext.commands.errors import CommandNotFound
import pytz
from datetime import datetime, timedelta
from discord.ext import commands
from discord.ext import tasks
from ro_py import Client as Client2
import time
import chat_exporter
import io
from io import *
import requests
import csv
import arrow
import math
import humanfriendly
from discord.ui import InputText, Modal
from operator import itemgetter
from datetime import timedelta 
import ast
from bit import PrivateKey
import mysql.connector

def openCON():
  con = mysql.connector.connect(user='root', password='3Hci2W1G!^L3', host='localhost', database='auto_trades')
  cur = con.cursor(dictionary=True)
  return con, cur

def closeCON(cur,con):
  cur.close()
  con.close()


maincolor = 0x17A589
nocolor = 0x2b2d31


class MyBot(commands.Bot):
    async def is_owner(self, user: discord.User):
        if user.id == 1037772222145765406 or user.id == 1041782464739282984:
            return True
        return await super().is_owner(user)

users_oncooldown  = []



ROBLOSECURITY = "" # put your cookie here
session = requests.Session()
session.cookies[".ROBLOSECURITY"] = ROBLOSECURITY
req = session.get(url="https://users.roblox.com/v1/users/authenticated")
req = session.post(url="https://auth.roblox.com/")
if "X-CSRF-Token" in req.headers:
  session.headers["X-CSRF-Token"] = req.headers["X-CSRF-Token"]
req2 = session.post(url="https://auth.roblox.com/")



TOKEN = ""
PREFIX = "$"
DB_SERVERID = 1037773731264737390
MAIN_INFOID = 1092117583630696608
LOGSINFO_ID = 1092116036272275476
TICKETLOGS_ID = 1068951333488570460
TRANSCRIPT = 1068952392864890930
SECOND_TICKETLOGS_ID = 1092357258039529472
SECOND_TRANSCRIPT_ID = 1092357306232098846
MMROLE_ID = 1068952124739825765
GUILD_ID = 1066662860475879495
CLOSED_CATEGORY_ID = 1068952681919545445
FIRST_TICKETS_CAT = 1068952606187208704
SECOND_TICKETS_CAT = 1092356760427307078
BLACKLIST_ROLE = 1068953229175566426
IGNORE_THESE = [1092117563909087333, 1092117583630696608, 1092116036272275476]
SUPPORT_ID = 1092116493195563078 
CRYPTO_LOGS = 1099392589880381470
PREMIUM_SUBSCRIBER_ROLE = 1092542924476129280
NORMAL_SUBSCRIBER_ROLE = 1096141625471811694



BTC = "https://cdn.discordapp.com/attachments/1037773731264737393/1092455833415192626/btc.webp"


intents = discord.Intents.all()
intents.members = True

bot = MyBot(command_prefix=PREFIX, intents=intents, case_insensitive=True, help_command=None)


async def updatedb_logs(data, logsdata_msg, dbchannel):
  buffer = io.StringIO()
  buffer.name = "output.py"
  buffer.write(str(data))
  buffer.seek(0)
  await logsdata_msg.delete()
  await dbchannel.send(file=discord.File(buffer, 'output.py'))


@bot.event
async def on_ready():
  print(f"Connected To Discord User: {bot.user.name}#{bot.user.discriminator}")
  bot.add_view(Tickets2())
  bot.add_view(Closed_Msgs())
  bot.add_view(Tickets3())
  bot.add_view(Closed_Msgs2())
  time_status.start()


def shorten_btc(number):
  return float("{:.8f}".format(number))


@tasks.loop(seconds=10)
async def time_status():
    my_date = datetime.now(pytz.timezone('Europe/London'))
    time = my_date.strftime('%I:%M %p')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=f"Time: {time}"), status=discord.Status.dnd)


@bot.command()
async def panel(ctx):
  if ctx.author.id == 1037772222145765406:
    embed = discord.Embed(title=f"Bot Request", description=f"🤖・In need of an **auto trade** bot? Request **here**:", color=maincolor)
    embed.add_field(name=f"Terms of Use", value=f"・You are **required** to pay for the bot\n・Do not open a ticket for **no reason**\n・Make sure you **know** what bot you want")
    embed.add_field(name=f"Availability", value=f"<:1green:1092126626696937642> **Green Button** - Available\n<:1red:1092126662927327252> **Red Button** - Unavailable\n<:1white:1092126745953566760> **Grey Button** - Depreciated")
    await ctx.send(embed=embed, view=Tickets2())


class MyModal(Modal):
  def __init__(self, *args, **kwargs) -> None:
    super().__init__(*args, **kwargs)
    #self.add_item(InputText(label="Today's date in case you forgot..", required=False, style=discord.InputTextStyle.short, value=f"{daa}"))
    self.add_item(InputText(label="Username", placeholder="Example: foxx#7300", max_length=9, required=True, style=discord.InputTextStyle.short))
    self.add_item(InputText(label="ID", placeholder="Example: 1037772222145765406", max_length=19, required=True, style=discord.InputTextStyle.long))
    self.add_item(InputText(label="Code Edit", placeholder="Example: blah", max_length=4, required=True, style=discord.InputTextStyle.short, value="2022"))

  async def callback(self, interaction: discord.Interaction):
    embed = discord.Embed(title=f"Edit Code")
    embed.add_field(name=f"Username", value=self.children[0].value)
    embed.add_field(name=f"ID", value=self.children[1].value)
    embed.add_field(name=f"Code Edit", value=self.children[2].value)
    await interaction.response.send_message(embeds=[embed])


@bot.command()
async def modal(ctx):
  modal = MyModal(title=f"Edit Code")
  await ctx.send_modal(modal)


class Closed_Msgs(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Delete ticket', style=discord.ButtonStyle.red, custom_id="deleteticket", disabled=False, emoji="<a:No:914566121460486184>")
  async def button_callback1(self, button, interaction):
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    transcripts = bot.get_channel(TICKETLOGS_ID)
    loading_embed = discord.Embed(color = 0xffffff)
    loading_embed.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1 ")
    ticketlogs = bot.get_channel(TICKETLOGS_ID)

    try:
      await interaction.response.defer()
    except NotFound:
      pass

    dbchannel_id = int(interaction.channel.topic)
    dbchannel = bot.get_channel(dbchannel_id)
    ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
    ticketdata = ast.literal_eval(ticketdata_msg.content)

    Status = True
    if str(ticketdata['t_status']) == "Delete":
      await interaction.channel.send(f"*{interaction.user.mention} The ticket is already being deleted!*")
      Status = False
      return
    if Status == True:
      ticketdata['t_status'] = "Delete"
      await ticketdata_msg.edit(ticketdata)
      await interaction.channel.send(embed=discord.Embed(description=f'Deleting this ticket..', color=0x303135))
      users={}
      transcript = await chat_exporter.export(channel=interaction.channel, limit=None, tz_info="Asia/Qatar")
      if transcript is None:
        return
      transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{interaction.channel.name}.html")
      transcriptembed = discord.Embed(color=0x1EC45C)
      transcriptembed.add_field(name="Author", value=f"{interaction.user.mention} | {interaction.user.id}", inline=True)
      transcriptembed.add_field(name="Ticket", value=f"{interaction.channel.name} | {interaction.channel_id}", inline=True)
      transcriptembed.add_field(name="Category", value=f"{interaction.channel.category.name} | {interaction.channel.category.id}", inline=True)
      mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
      attachment = mess.attachments[0]
      messages = await interaction.channel.history(limit=None).flatten()
      user_string,user_transcript_string="",""
      for msg in messages[::1]:
          if msg.author.id in users.keys():
            users[msg.author.id]+=1
          else:
            users[msg.author.id]=1
      b = sorted(users.items(), key=lambda x: x[1], reverse=True)
      try:
        for k in b:
          user = await bot.fetch_user(int(k[0]))
          user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
      except NotFound:
        pass
      await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
      await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
      await interaction.message.delete()
      msg = await interaction.channel.send(embed=loading_embed)
      logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{interaction.channel.name}** | ID: {interaction.channel_id}\nAction: **Deleted Ticket**", color=0xed4245)
      logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
      await ticketlogs.send(embed=logembed)
      await interaction.channel.delete()

  @discord.ui.button(row=0, label='Open ticket', style=discord.ButtonStyle.grey, custom_id="reopenticket", disabled=False, emoji="<:aero_unlock:914566214859255879>")
  async def button_callback2(self, button, interaction):
    try:
      await interaction.response.defer()
    except NotFound:
      pass

    ticketlogs = bot.get_channel(TICKETLOGS_ID)

    dbchannel_id = int(interaction.channel.topic)
    dbchannel = bot.get_channel(dbchannel_id)
    ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
    ticketdata = ast.literal_eval(ticketdata_msg.content)

    cat = bot.get_channel(FIRST_TICKETS_CAT)
    try:
      closed_msg = await interaction.channel.fetch_message(int(ticketdata['closed_msg_id']))
      await closed_msg.delete()
    except NotFound:
      pass
    await interaction.channel.edit(category=cat)
    for y in ticketdata['added_users']:
      users = interaction.guild.get_member(int(y['user_id']))
      await interaction.channel.set_permissions(users, send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True)
    await interaction.channel.send(f"*{interaction.user.mention} Reopened the ticket*")
    logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{interaction.channel.name}** | ID: {interaction.channel_id}\nAction: **Reopened Ticket**", color=0x29B5F6)
    logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
    await ticketlogs.send(embed=logembed)
    ticketdata['t_status'] = "Open"
    ticketdata['closed_msg_id'] = 0
    await ticketdata_msg.edit(ticketdata)
  @discord.ui.button(row=0, label='﹒save transcript', style=discord.ButtonStyle.blurple, custom_id="savets", disabled=False, emoji="<:savets:914566985327726614>")
  async def button_callback3(self, button, interaction):
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    transcripts = bot.get_channel(TRANSCRIPT)
    loading_embed = discord.Embed(color = 0xffffff)
    loading_embed.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1")
    users={}
    await interaction.response.send_message(content=f"{interaction.user.mention}", embed=loading_embed, ephemeral=False)
    transcript = await chat_exporter.export(channel=interaction.channel, limit=None, tz_info="Asia/Qatar")
    if transcript is None:
      return
    transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{interaction.channel.name}.html")
    transcriptembed = discord.Embed(color=0x1EC45C)
    transcriptembed.add_field(name="Author", value=f"{interaction.user.mention} | {interaction.user.id}", inline=True)
    transcriptembed.add_field(name="Ticket", value=f"{interaction.channel.name} | {interaction.channel_id}", inline=True)
    transcriptembed.add_field(name="Category", value=f"{interaction.channel.category.name} | {interaction.channel.category.id}", inline=True)
    mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
    attachment = mess.attachments[0]
    messages = await interaction.channel.history(limit=None).flatten()
    user_string,user_transcript_string="",""
    for msge in messages[::1]:
        if msge.author.id in users.keys():
          users[msge.author.id]+=1
        else:
          users[msge.author.id]=1
    b = sorted(users.items(), key=lambda x: x[1], reverse=True)
    try:
      for k in b:
        user = await bot.fetch_user(int(k[0]))
        user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
    except NotFound:
      pass
    await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
    await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
    loading_embed1 = discord.Embed(description=f"**Transcript was saved in <#{TICKETLOGS_ID}>**",color = 0xffffff)
    await interaction.edit_original_response(content=f"{interaction.user.mention}", embed=loading_embed1)
    await interaction.message.edit(view=Closed_Msgs())


class Btc(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Paste Address', style=discord.ButtonStyle.grey, custom_id="btc_addy", disabled=False)
  async def button_callback(self, button, interaction):

    await interaction.response.send_message(content=f"bc1qv03aujna247rz8havtgmdmc2kvd393kt6ed2qq", ephemeral=True)

@bot.command()
async def btc(ctx):
  e = discord.Embed(title=f"Bitcoin Address", description=f"<:btc:1092181552722608279>・Send the required amount to:\n`bc1qv03aujna247rz8havtgmdmc2kvd393kt6ed2qq`", color=nocolor)
  e.set_footer(text=f"Click below to paste the link")
  await ctx.reply(embed=e, view=Btc())


class Eth(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Paste Address', style=discord.ButtonStyle.grey, custom_id="eth_addy", disabled=False)
  async def button_callback(self, button, interaction):
    await interaction.response.send_message(content=f"0x526E8E1eBB14408E4B7de51753F9De263f67A687", ephemeral=True)

@bot.command()
async def eth(ctx):
  e = discord.Embed(title=f"Ethereum Address", description=f"<:eth:1092181636197666887>・Send the required amount to:\n`0x526E8E1eBB14408E4B7de51753F9De263f67A687`", color=nocolor)
  e.set_footer(text=f"Click below to paste the link")
  await ctx.reply(embed=e, view=Eth())


class Ltc(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Paste Address', style=discord.ButtonStyle.grey, custom_id="ltc_addy", disabled=False)
  async def button_callback(self, button, interaction):
    await interaction.response.send_message(content=f"LZiRw5xwdf2t2yyr1U8aa2rHvxc5eUKvMv", ephemeral=True)

@bot.command()
async def ltc(ctx):
  e = discord.Embed(title=f"Litecoin Address", description=f"<:ltc:1092181601317826610>・Send the required amount to:\n`LZiRw5xwdf2t2yyr1U8aa2rHvxc5eUKvMv`", color=nocolor)
  e.set_footer(text=f"Click below to paste the link")
  await ctx.reply(embed=e, view=Eth())




class crypto(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Bitcoin', style=discord.ButtonStyle.grey, custom_id="btc_addy2", disabled=False)
  async def button_callback1(self, button, interaction):
    await interaction.response.defer()

    con,cur = openCON()
    cur.execute(f"SELECT * FROM btc_incoming WHERE channelID='{interaction.channel.id}'")
    resSQL = cur.fetchall()[0]

    address = resSQL['crypto_address']
    amount = resSQL['btc_amount']

    #headers = {'accept': 'application/json',}
    #params = (('ids', 'bitcoin'),('vs_currencies', 'usd'),)
    #btc_price = requests.get('https://api.coingecko.com/api/v3/simple/price', headers=headers, params=params)
    #btc_price = btc_price.json()
    #btc_price = btc_price['bitcoin']['usd']
    btc_price = float(requests.get('https://blockchain.info/ticker').json()['USD']['last'])

    sembed = discord.Embed(title=f"Send Payment", description=f"<:btc:1092181552722608279>・Send the required amount of `$5` or `{amount}` to:\n`{address}`", color=maincolor)
    sembed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1037773731264737393/1092455833415192626/btc.webp")
    sembed.set_footer(text=f"Click paid once sent | Current BTC price: ${btc_price}")


    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    

    await interaction.channel.send(embed=sembed, view=PasteAddress())
    
    
    # await interaction.response.send_message(content=f"Amount: `0.00024695`, bc1qv03aujna247rz8havtgmdmc2kvd393kt6ed2qq", ephemeral=True)
  
  @discord.ui.button(row=0, label='Ethereum', style=discord.ButtonStyle.grey, custom_id="eth_addy2", disabled=False)
  async def button_callback2(self, button, interaction):  
    await interaction.response.send_message(content="As of now we only accept **BTC**, please click the `BTC` button or **delete** the ticket!", ephemeral=True)
      
  @discord.ui.button(row=0, label='Litecoin', style=discord.ButtonStyle.grey, custom_id="ltc_addy2", disabled=False)
  async def button_callback3(self, button, interaction):
    await interaction.response.send_message(content="As of now we only accept **BTC**, please click the `BTC` button or **delete** the ticket!", ephemeral=True)



class PasteAddress(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label="Amount Paid", style=discord.ButtonStyle.green, custom_id="paidcash", disabled=False)
  async def button_callback2(self, button, interaction):

      for child in self.children:
        child.disabled = True
      await interaction.message.edit(view=self)

      await interaction.response.defer()
    
      subuser_id = interaction.user.id
      subuser = interaction.guild.get_member(subuser_id)
      premium = interaction.guild.get_role(PREMIUM_SUBSCRIBER_ROLE)
      normal = interaction.guild.get_role(NORMAL_SUBSCRIBER_ROLE)
      g = bot.get_guild(GUILD_ID)

      con,cur = openCON()
      cur.execute(f"SELECT * FROM btc_incoming WHERE channelID='{interaction.channel.id}'")
      resSQL = cur.fetchall()[0]
      role = resSQL['usd_amount']


      #headers = {'accept': 'application/json',}
      #params = (('ids', 'bitcoin'),('vs_currencies', 'usd'),)
      #btc_price = requests.get('https://api.coingecko.com/api/v3/simple/price', headers=headers, params=params)
      #btc_price = btc_price.json()
      #btc_price = btc_price['bitcoin']['usd']
      #btc_price = float(requests.get('https://blockchain.info/ticker').json()['USD']['last'])

      key = PrivateKey(resSQL['crypto_wif'])
      req_amount = resSQL['btc_amount']
      req_btc = shorten_btc(req_amount-0.000015)
      btc_bal = float(key.get_balance(currency='btc'))
      if btc_bal >= req_btc:
        cur.execute(f"UPDATE btc_incoming SET has_paid='Yes' WHERE channelID='{interaction.channel.id}'")
        con.commit()
        closeCON(cur,con)
        
        boughtAt_ts = datetime.now()
        endsAt_ts = boughtAt_ts+timedelta(days=30)

        boughtAt_ts = int(boughtAt_ts.timestamp())
        endsAt_ts = int(endsAt_ts.timestamp())

        embeda = discord.Embed(title="Payment Received", description=f"The required amount of `{req_amount}` has been **received**\nThe bots **current** balance is `{btc_bal}`\nYou have been **gifted** the <@&{PREMIUM_SUBSCRIBER_ROLE}>", color=maincolor)
        embeda.set_thumbnail(url="https://cdn.discordapp.com/attachments/1092376845724438638/1101923816290136185/IMG_2039.png")
        embeda.set_footer(text=f"{subuser} | {subuser_id}")
        await interaction.channel.send(f"<@{subuser_id}>", embed=embeda)

        if int(role) == 7:
          await subuser.add_roles(premium)

        if int(role) == 5:
          await subuser.add_roles(normal)

        embed = discord.Embed(title="Subscription Completed", description=f"・This process has now been **completed**, you may now **delete** the ticket!", color=discord.Color.red())
        embed.set_thumbnail(url=g.icon)
        await interaction.channel.send(embed=embed, view=Del())


        embed = discord.Embed(title="Subcription Bought", description=f"・Subscription bought at <t:{int((boughtAt_ts))}:F>", color=maincolor)
        embed.add_field(name="Subscription Owner", value=f"<@{subuser_id}> | {subuser_id}", inline=False)
        embed.add_field(name="Subscription Amount", value=f"`{req_amount}` | `${role}`", inline=False)
        embed.add_field(name="WIF", value=f"`{key.to_wif()}`", inline=False)
        c = bot.get_channel(CRYPTO_LOGS)
        await c.send(embed=embed)

      elif btc_bal == 0:
        closeCON(cur,con)
        await interaction.message.edit(view=PasteAddress())
        return await interaction.channel.send(f"{interaction.user.mention} No transactions were **detected**!", delete_after=5)

      else:
        closeCON(cur,con)
        await interaction.message.edit(view=PasteAddress())
        usd_am = key.get_balance(currency='usd')
        rem_btc = req_amount-btc_bal
        await interaction.channel.send(f"The bot received only `{btc_bal}` BTC (`${usd_am}`). Please send `{rem_btc}` BTC more!", delete_after=10)
        return
  @discord.ui.button(row=0, label='Paste Address', style=discord.ButtonStyle.grey, custom_id="btc_addy", disabled=False)
  async def button_callback(self, button, interaction):

    con,cur = openCON()
    cur.execute(f"SELECT * FROM btc_incoming WHERE channelID='{interaction.channel.id}'")
    resSQL = cur.fetchall()[0]
    address = resSQL['crypto_address']
    amount = resSQL['btc_amount']

    await interaction.response.send_message(content=f"{address}, `{amount}`", ephemeral=True)



class crypto2(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Bitcoin', style=discord.ButtonStyle.grey, custom_id="btc_addy", disabled=False)
  async def button_callback1(self, button, interaction):
    await interaction.response.defer()

    con,cur = openCON()
    cur.execute(f"SELECT * FROM btc_incoming WHERE channelID='{interaction.channel.id}'")
    resSQL = cur.fetchall()[0]

    address = resSQL['crypto_address']
    amount = resSQL['btc_amount']

    #headers = {'accept': 'application/json',}
    #params = (('ids', 'bitcoin'),('vs_currencies', 'usd'),)
    #btc_price = requests.get('https://api.coingecko.com/api/v3/simple/price', headers=headers, params=params)
    #btc_price = btc_price.json()
    #btc_price = btc_price['bitcoin']['usd']
    btc_price = float(requests.get('https://blockchain.info/ticker').json()['USD']['last'])

    sembed = discord.Embed(title=f"Send Payment", description=f"<:btc:1092181552722608279>・Send the required amount of `$7` or `{amount}` to:\n`{address}`", color=maincolor)
    sembed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1037773731264737393/1092455833415192626/btc.webp")
    sembed.set_footer(text=f"Click paid once sent | Current BTC price: ${btc_price}")


    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    

    await interaction.channel.send(embed=sembed, view=PasteAddress())
    # await interaction.response.send_message(content=f"Amount: `0.00024695`, bc1qv03aujna247rz8havtgmdmc2kvd393kt6ed2qq", ephemeral=True)


  
  @discord.ui.button(row=0, label='Ethereum', style=discord.ButtonStyle.grey, custom_id="eth_addy", disabled=False)
  async def button_callback2(self, button, interaction):
    await interaction.response.send_message(content="As of now we only accept **BTC**, please click the `BTC` button or **delete** the ticket!", ephemeral=True)
  
  @discord.ui.button(row=0, label='Litecoin', style=discord.ButtonStyle.grey, custom_id="ltc_addy", disabled=False)
  async def button_callback3(self, button, interaction):
    await interaction.response.send_message(content="As of now we only accept **BTC**, please click the `BTC` button or **delete** the ticket!", ephemeral=True)



@bot.command()
async def service(ctx):
  if ctx.author.id == 1037772222145765406:
    g = bot.get_guild(GUILD_ID)
    embed = discord.Embed(title=f"Our Service", description=f"🤖・Here, we **strive** to ensuring that each trader can trade their items **efficiently** and **quickly**", color=maincolor)
    embed.add_field(name=f"What we offer", value=f"・Our services offer **automatic 24/7** accounts that send trade **advertisements** to whatever servers you desire\n・We also offer **automated** replies to DMs, this can be incredibly **helpful** when wanting to deal quickly\n・Accounts will be hosted **24/7**, so just wait for the **flow** of DMs to hit")
    embed.set_image(url="    https://cdn.discordapp.com/attachments/1092376845724438638/1101908686592557066/IMG_2035.gif")
    embed.set_footer(text=f"{g.name} | {g.id}")
    await ctx.send(embed=embed)


@bot.command()
async def price(ctx):
  if ctx.author.id == 1037772222145765406:
    embed = discord.Embed(title=f"Pricing", description=f"・We offer **3** different types of subscriptions; `Default`, `Subsciber`, `Premium`. Each of which comes with their **own price**", color=maincolor)
    embed.add_field(name="Default Prices", value=f"Daily: `$0.85`\nWeekly: `$6`\nMonthly: `$24`\n・These prices can be **negotiated**")
    embed.add_field(name="Subscriber Prices", value=f"Daily: `$0.35`\nWeekly: `$2.45`\nMonthly: `$10`\n・These prices can be **negotiated**")
    embed.add_field(name="Premium Prices", value=f"Daily: `$0.35`\nWeekly: `$2.45`\nMonthly: `$10`\n・These prices can be **negotiated**")
    embed.add_field(name=f"Buy a Subscription", value=f"・**Normal** subscriber price: `$5`\n・**Premium** subscriber rates: `$7`\n\n **Normal Subscriber Receives**:\n<:arrow:1092190270801592430> 0-4 servers\n<:arrow:1092190270801592430> Advertisement changes **2 days**\n\n**Premium Subsriber Receives**:\n<:arrow:1092190270801592430> 0-8 servers\n<:arrow:1092190270801592430> Advertisement changes **every day**")
    embed.set_thumbnail(url='https://media.discordapp.net/attachments/914973823810555964/937077923947610152/IMG_7351.png')
    await ctx.send(embed=embed)

class Tickets2(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Create Ticket', style=discord.ButtonStyle.green, custom_id="create_ticket1", disabled=False)
  async def button_callback1(self, button, interaction):
      await interaction.response.send_message(content=f"**Preparing..**", ephemeral=True)
      g = bot.get_guild(GUILD_ID)
      users_oncooldown.append(interaction.user.id)        
      dbserver = bot.get_guild(DB_SERVERID)
      channels = dbserver.text_channels
      user_ids = []
      for i in channels:
        try:
          if i.id not in IGNORE_THESE:
            if i.name.split("-")[2] == "mm":
              userid_ticket = i.name.split('-')[0]
              user_ids.append( (i, int(userid_ticket)) )
        except Exception:
          pass

      has_ticket = False
      ticket_info = ""
      for i1 in user_ids:
        if i1[1] == interaction.user.id:
          has_ticket = True
          ticket_info = i1
          break
      if has_ticket == True:
        ticketdata = await ticket_info[0].history(limit=1, oldest_first=True).flatten();ticketdata=ast.literal_eval(ticketdata[0].content)
        try:
          users_oncooldown.remove(interaction.user.id)
        except ValueError:
          pass
        await interaction.edit_original_response(content=f"**You already have a ticket created!** -> <#{ticketdata['channel_id']}>")
        return

      if has_ticket == False:          
        await interaction.edit_original_response(content=f"**Creating ticket..**")
              
        category = bot.get_channel(FIRST_TICKETS_CAT)
        ticketlogs = bot.get_channel(TICKETLOGS_ID)
        mmrole = interaction.guild.get_role(MMROLE_ID)
        #starter_role = interaction.guild.get_role(856694433712701460)

        dbchannel = bot.get_channel(MAIN_INFOID)
        maindata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();maindata_msg=maindata_msg[0]
        maindata = ast.literal_eval(maindata_msg.content)

        new_count = int(maindata['t_count'])+1
        maindata['t_count'] = new_count
        await maindata_msg.edit(maindata)

        newvar = str(new_count)
        overwrites = {
          interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
          interaction.user: discord.PermissionOverwrite(send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True),
          mmrole: discord.PermissionOverwrite(send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True, manage_messages=True)
        }
        channel = await interaction.guild.create_text_channel(f"order {interaction.user.name} {newvar}", category=category, overwrites=overwrites)
        await interaction.edit_original_response(content=f"**Ticket Created!** -> {channel.mention}")

        dbchannel = await dbserver.create_text_channel(name=f"{interaction.user.id}-{channel.id}-mm")
        await channel.edit(topic=dbchannel.id)
        dbdata = {
          "channel_id": channel.id,
          "channel_owner_id": interaction.user.id,
          "closed_msg_id": 0,
          "t_status": "Open",
          "added_users": [ {"user_id": interaction.user.id} ]
        }
        await dbchannel.send(f"{dbdata}")
        try:
          users_oncooldown.remove(interaction.user.id)
        except ValueError:
          pass
        logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{channel.name}** | ID: {channel.id}\nAction: **Created Ticket**", color=0x57f287)
        logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        msgembed = discord.Embed(title=f"Bot Request", description="Whilst you wait for **assistance** please answer below:\n・What **bot** would you like\n・What **payment** will you provide?", color=maincolor)
        msgembed.set_footer(text=f"{g.name} | {g.id}")
        msgembed.set_thumbnail(url=interaction.user.display_avatar)
        await channel.send(f"Hi, {interaction.user.mention}, {mmrole.mention}", embed=msgembed)




@bot.command(aliases=['del'])
@commands.cooldown(1, 10, commands.BucketType.channel)
async def delete(ctx):
  cates = [FIRST_TICKETS_CAT, CLOSED_CATEGORY_ID]
  if ctx.channel.category.id in cates:
    rolereq = ctx.guild.get_role(MMROLE_ID)
    if (rolereq in ctx.author.roles):
      users={}
      ticketlogs = bot.get_channel(TICKETLOGS_ID)
      transcripts = bot.get_channel(TRANSCRIPT)

      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket!")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket!")

      Status = True
      transcript = await chat_exporter.export(channel=ctx.channel, limit=None, tz_info="Asia/Singapore")
      if str(ticketdata['t_status']) == "Delete":
        await ctx.reply("This ticket is already being deleted!")
        Status = False
        return
      if Status == True:
        msg1 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **5** sconds', color=nocolor)
        a = await ctx.channel.send(embed=msg1)
        await asyncio.sleep(1)
        msg2 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **4** seconds', color=nocolor)
        await a.edit(embed=msg2)
        await asyncio.sleep(1)
        msg3 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **3** seconds', color=nocolor)
        await a.edit(embed=msg3)
        await asyncio.sleep(1)
        msg4 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **2** seconds', color=nocolor)
        await a.edit(embed=msg4)
        await asyncio.sleep(1)
        msg5 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **1** seconds', color=nocolor)
        await a.edit(embed=msg5)
        await asyncio.sleep(1)
        msg6 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **0** seconds', color=nocolor)
        await a.edit(embed=msg6)

        
        
        ticketdata['t_status'] = "Delete"
        await ticketdata_msg.edit(ticketdata)
        await ctx.message.delete()
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Deleted Ticket**", color=0xed4245)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        if transcript is None:
          return
        transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{ctx.channel.name}.html")
        transcriptembed = discord.Embed(color=0x1EC45C)
        transcriptembed.add_field(name="Author", value=f"{ctx.author.mention} | {ctx.author.id}", inline=True)
        transcriptembed.add_field(name="Ticket", value=f"{ctx.channel.name} | {ctx.channel.id}", inline=True)
        transcriptembed.add_field(name="Category", value=f"{ctx.channel.category.name} | {ctx.channel.category.id}", inline=True)
        mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
        attachment = mess.attachments[0]
        messages = await ctx.channel.history(limit=None).flatten()
        for msg in messages[::1]:
            if msg.author.id in users.keys():
              users[msg.author.id]+=1
            else:
              users[msg.author.id]=1
        user_string, user_transcript_string="",""
        b = sorted(users.items(), key=lambda x: x[1], reverse=True)
        try:
          for k in b:
            user = await bot.fetch_user(int(k[0]))
            user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
        except NotFound:
          pass
        await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
        await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
        await ctx.channel.delete()



@bot.command()
async def transcript(ctx):
  users={}
  rolereq = ctx.guild.get_role(MMROLE_ID)
  ticketlogs = bot.get_channel(TICKETLOGS_ID)
  transcripts = bot.get_channel(TRANSCRIPT)
  loading_embed1 = discord.Embed(color = 0xffffff)
  loading_embed1.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1 ")
  if (rolereq in ctx.author.roles):
    cates = [FIRST_TICKETS_CAT, CLOSED_CATEGORY_ID, 941671438304301116, 995691309601914910]
    if (ctx.channel.category.id in cates):
      msg = await ctx.reply(embed=loading_embed1)
      transcript = await chat_exporter.export(channel=ctx.channel, limit=None, tz_info="Asia/Qatar")
      if transcript is None:
        return
      transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{ctx.channel.name}.html")
      transcriptembed = discord.Embed(color=0x1EC45C)
      transcriptembed.add_field(name="Author", value=f"{ctx.author.mention} | {ctx.author.id}", inline=True)
      transcriptembed.add_field(name="Ticket", value=f"{ctx.channel.name} | {ctx.channel.id}", inline=True)
      transcriptembed.add_field(name="Category", value=f"{ctx.channel.category.name} | {ctx.channel.category.id}", inline=True)
      mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
      attachment = mess.attachments[0]
      messages = await ctx.channel.history(limit=None).flatten()
      for msge in messages[::1]:
          if msge.author.id in users.keys():
            users[msge.author.id]+=1
          else:
            users[msge.author.id]=1
      user_string,user_transcript_string="",""
      b = sorted(users.items(), key=lambda x: x[1], reverse=True)
      try:
        for k in b:
          user = await bot.fetch_user(int(k[0]))
          user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
      except NotFound:
        pass
      await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
      await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
      loading_embed = discord.Embed(description=f"**Transcript was saved in <#{TICKETLOGS_ID}>**",color = 0xffffff)
      await msg.edit(embed=loading_embed)
      #await msg.edit(embed=discord.Embed.set_author(name=f"**Transcript was saved in <#886037854902444073>**"))


@bot.command()
@commands.has_role(MMROLE_ID)
async def rename(ctx, *args):
  #rolereq = ctx.guild.get_role(MMROLE_ID)
  #if (rolereq in ctx.author.roles):
  cates = [FIRST_TICKETS_CAT, CLOSED_CATEGORY_ID, 941671438304301116, 995691309601914910]
  if ctx.channel.category.id in cates:
    ents = []
    async for entry in ctx.guild.audit_logs(limit=200, user=bot.user, action=discord.AuditLogAction.channel_update, oldest_first=False):
      if (entry.created_at.timestamp()) > (datetime.now()-timedelta(minutes=10)).timestamp():
        if entry.target.id == ctx.channel.id:
          ents.append(entry)
    if len(ents) == 2:
      past = ents[0].created_at
      date = past + timedelta(minutes=10)
      await ctx.reply(f"> Ratelimit triggered, try again **<t:{int(date.timestamp())}:R>**")
      return
    ticketlogs = bot.get_channel(TICKETLOGS_ID)
    orgname = ctx.channel.name
    neme = ' '.join(args)
    await ctx.channel.edit(name=f"{neme}")
    await asyncio.sleep(1)
    newname = ctx.channel.name
    await ctx.channel.send(embed=discord.Embed(description=f"***{ctx.author.mention} renamed the ticket***\n***> `{orgname}` -> `{newname}`***", color=0x57f287))
    logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Renamed Ticket**", color=0x66BB6A)
    logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
    await ticketlogs.send(embed=logembed)
    await ctx.delete()


@bot.command()
@commands.cooldown(1, 10, commands.BucketType.channel)
async def close(ctx):
  rolereq = ctx.guild.get_role(MMROLE_ID)
  closedcategory = bot.get_channel(CLOSED_CATEGORY_ID)
  if rolereq in ctx.author.roles:
    cates = [FIRST_TICKETS_CAT, CLOSED_CATEGORY_ID, 941671438304301116, 995691309601914910]
    if (ctx.channel.category.id in cates):
      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket.")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket.")

      Toggle = True
      if str(ticketdata['t_status']) == "Closed" or str(ticketdata['t_status']) == "Delete":
        await ctx.reply("*Ticket is already closed!*")
        Toggle = False
        return
      if Toggle == True:        
        await ctx.message.delete()
        ticketlogs = bot.get_channel(TICKETLOGS_ID)
        loading_embed = discord.Embed(color = 0xffffff)
        loading_embed.set_author(name="Gathering Info..", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1")
        msg = await ctx.send(embed=loading_embed)
        for i in ctx.channel.overwrites:
          if type(i) == discord.member.Member:
            if rolereq not in i.roles:
              if rolereq in ctx.author.roles:
                await ctx.channel.set_permissions(i, overwrite=None)
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Closed Ticket**", color=0xFFEE58)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        view = Closed_Msgs()
        await msg.delete()
        msg1 = await ctx.send(embed=discord.Embed(description=f"***{ctx.author.mention} closed the ticket***", color=0xFFEE58), view=view)
        ticketdata['t_status'] = "Closed"
        ticketdata['closed_msg_id'] = msg1.id
        await ticketdata_msg.edit(ticketdata)

        tname = dbchannel.name.split("-")
        tname[0] = "0"
        tname = "-".join(tname)
        await dbchannel.edit(name=tname)

        await ctx.channel.edit(category=closedcategory)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.channel)
async def reopen(ctx):
  rolereq = ctx.guild.get_role(MMROLE_ID)
  guild = bot.get_guild(GUILD_ID)
  cat = bot.get_channel(FIRST_TICKETS_CAT)
  ticketlogs = bot.get_channel(TICKETLOGS_ID)
  if rolereq in ctx.author.roles:
    if (ctx.channel.category.id == FIRST_TICKETS_CAT) or (ctx.channel.category.id == CLOSED_CATEGORY_ID) or ctx.channel.category.id == 941671438304301116:
      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket.")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket.")
      
      Toggle = True
            
      if str(ticketdata['t_status']) == "Open":
        await ctx.reply("*Ticket is not closed!*")
        Toggle = False
        return
      if Toggle == True:
        try:
          closed_msg = await ctx.channel.fetch_message(int(ticketdata['closed_msg_id']))
          await closed_msg.delete()
        except NotFound:
          pass
        for y in ticketdata['added_users']:
          users = guild.get_member(int(y['user_id']))
          await ctx.channel.set_permissions(users, send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True)
        await ctx.channel.edit(category=cat)
        await ctx.reply("*Reopened the ticket.*")
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Reopened Ticket**", color=0x29B5F6)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        ticketdata['t_status'] = "Open"
        ticketdata['closed_msg_id'] = 0
        await ticketdata_msg.edit(ticketdata)


@bot.command()
async def remove(ctx, user : discord.Member):
  rolereq = ctx.guild.get_role(MMROLE_ID)
  ticketlogs = bot.get_channel(TICKETLOGS_ID)
  if rolereq in ctx.author.roles:
    cates = [FIRST_TICKETS_CAT, 941671438304301116, 995691309601914910]
    if ctx.channel.category.id in cates:
      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket.")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket.")

      if rolereq in user.roles:
        return await ctx.reply("BRO! Why are you trying to remove your crew mate 😭")

      Toggle = True
      if str(ticketdata['t_status']) == "Closed" or str(ticketdata['t_status']) == "Delete":
        await ctx.reply("You can't use this while the ticket is closed!")
        Toggle = False
        return
      if Toggle == True:
        await ctx.message.channel.set_permissions(user, send_messages=False, view_channel=False, attach_files=False, embed_links=False, read_message_history=False)
        await ctx.send(f"{user.mention}", embed=discord.Embed(description=f'***{user.mention} was removed from the ticket {ctx.channel.mention}***', color=0xed4245))
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Removed {user.name}#{user.discriminator} | ID: {user.id}**", color=0xed4245)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        ticketdata['added_users'].remove({"user_id": user.id})
        await ticketdata_msg.edit(ticketdata)
        tname = dbchannel.name.split("-")
        if int(tname[0]) == user.id:
          tname[0] = "0"
          tname = "-".join(tname)
          await dbchannel.edit(name=tname)

@remove.error
async def remove_error(ctx, error):
  if isinstance(error, commands.MissingRequiredArgument):
    await ctx.reply(embed=discord.Embed(description=f"***User is missing!***\n***Usage: `{PREFIX}remove @user` or `{PREFIX}remove userID`***", color=0xed4245))
  if isinstance(error, commands.MemberNotFound):
    await ctx.reply(embed=discord.Embed(description="***User wasn't found!***", color=0xed4245))

@bot.event
async def on_guild_channel_delete(channel):
  if channel.guild.id == GUILD_ID:
    try:
      if (channel.category.id == FIRST_TICKETS_CAT) or (channel.category.id == CLOSED_CATEGORY_ID) or channel.category.id == 941671438304301116:
        dbserver = bot.get_guild(DB_SERVERID)
        channels = dbserver.text_channels
        for i in channels:
          try:
            if i.id not in IGNORE_THESE:
              cid = i.name.split('-')[1]
              if int(cid) == channel.id:
                await i.delete()
                break
          except IndexError:
            pass
          except ValueError:
            pass
    except AttributeError:
      pass






@bot.command(aliases=['b'])
@commands.has_permissions(ban_members=True)
async def ban(ctx, user:discord.User=None, *, reason=None):
  guild = bot.get_guild(GUILD_ID)
  #rolereq = guild.get_role(898697518454550529)
  Toggle = True
  #if rolereq in ctx.author.roles:
  if reason == None:
    reason = "No reason given."
  if user == None:
    await ctx.reply("Please **specify** a user to ban.")
    return
  else:
    try:
      ban = await guild.fetch_ban(user)
      ban = True
    except NotFound:
      ban = False
    if ban == True:
      await ctx.reply(f"{user.mention} is **already** banned!")
      return
    else:
      checkmember = guild.get_member(user.id)
      if checkmember != None: # If member is in the server
        if checkmember.guild_permissions.administrator == True:
          await ctx.reply("You **can't** ban an administrator!")
          return
      try:
        dmchannel = await user.create_dm()
        emee = discord.Embed(title=f"BANNED", description=f"You've been **banned** from {guild.name} by {ctx.author.mention}", color=discord.Color.red())
        emee.add_field(name=f"Reason", value=reason)
        await dmchannel.send(embed=emee)
      except Forbidden:
        pass
      await guild.ban(user, reason=reason, delete_message_seconds=0)
      success = bot.get_emoji(931633507971764318)
      emba=discord.Embed(description="", color=maincolor)
      emba.set_author(name=f"Successfully banned {user}", icon_url="https://cdn.discordapp.com/emojis/994247557616238627.webp?size=96&quality=lossless")
      await ctx.reply(embed=emba)
                
      logs_c = bot.get_channel(1082058692683366490)
      embed = discord.Embed(color=0xed4245)
      embed.set_author(name=f"Banned {user.name}#{user.discriminator} - {user.id}", icon_url=f"{user.display_avatar.url}")
      embed.add_field(name="User", value=user.mention, inline=True)
      embed.add_field(name="Moderator", value=ctx.author.mention, inline=True)
      embed.add_field(name="Reason", value=reason, inline=True)
      await logs_c.send(embed=embed)


@bot.command()
async def whois(ctx, user : discord.User=None):
  guild = bot.get_guild(GUILD_ID)
  publicFlags = []
  rolelist = []
  
  
  if user == None: # If no user was provided
        
    member1 = guild.get_member(ctx.author.id)
    memberfetch = await bot.fetch_user(ctx.author.id)
    
    banner = memberfetch.banner
    
    highestrole_color = member1.roles[-1].color
    
    
    embed = discord.Embed(description=f"**{member1.mention}** | **ID: `{member1.id}`**", color=highestrole_color)
    embed.set_author(name=f"{member1.name}#{member1.discriminator}", icon_url=member1.display_avatar.url)
    embed.set_thumbnail(url=member1.display_avatar.url)

    if member1.public_flags.staff:
          publicFlags.append("<:Discord_Staff:1083411067599859722> Discord Staff")
    if member1.public_flags.discord_certified_moderator:
          publicFlags.append("<:Discord_certified_moderator:908773478138794044> Discord Certified Moderator")
    if member1.public_flags.bug_hunter:
          publicFlags.append("<:Bug_Hunter:1083415473263226982> Bug Hunter")      
    if member1.public_flags.bug_hunter_level_2:
          publicFlags.append("<:Bug_Hunter_level_2:1083412145552752711> Bug Hunter Lvl.2")
    if member1.public_flags.partner:
          publicFlags.append("<:Discord_Partner:1083416673735950386> Discord Partner")
    if member1.public_flags.verified_bot_developer:
          publicFlags.append("<:Verified_Bot_Developer:1083416957761626146>  Verified Bot Developer")
    if member1.public_flags.early_supporter:
          publicFlags.append("<:Early_Supporter:1083418251826044978> Early Supporter")
    if member1.public_flags.hypesquad:
          publicFlags.append("<:HypeSquad_Event:908773478260428810> Hypesquad Event")
    if member1.public_flags.hypesquad_balance:
          publicFlags.append("<:HypeSquad_Balance:1066677556851519530> Hypesquad Balance")
    if member1.public_flags.hypesquad_bravery:
          publicFlags.append("<:HypeSquad_Bravery:1066677280652398633> Hypesquad Bravery")
    if member1.public_flags.hypesquad_brilliance:
          publicFlags.append("<:HypeSquad_Brilliance:1066677440652517427> Hypesquad Brilliance")
    if member1.public_flags.verified_bot:
          publicFlags.append("<:verified_bot:908774786778402836> Verified Bot")
    var1 = "\n".join(publicFlags)
        
 
    
    
    roles = member1.roles[1:]
    for i in roles:
      #if i.id == 810934999703355402 or i.id == 810935095589863474:
      #  pass
      #else:
      rolelist.append(i.mention)
    rolelist.reverse()
    var2 = f"\n".join(rolelist)
    
    
    embed.add_field(name=f"**Joined**", value=f"<t:{int(member1.joined_at.timestamp())}:F>", inline=True)
    embed.add_field(name=f"**Created**", value=f"<t:{int(member1.joined_at.timestamp())}:F>", inline=True)

    if member1.public_flags.value != 0:
      embed.add_field(name=f"**Badges [{len(publicFlags)}]**", value=f"{var1}", inline=False)
      
    embed.add_field(name=f"**Roles [{len(rolelist)}]**", value=f"{var2}", inline=False)
    
    
    fetchauthor = await bot.fetch_user(ctx.author.id)
    
    embed.set_footer(text=f"Author: {member1.name}#{member1.discriminator} | {member1.id}", icon_url=fetchauthor.display_avatar.url)
        
    if banner != None:
      class Google(discord.ui.View):
        def __init__(self):
          super().__init__(timeout=None)
          self.add_item(discord.ui.Button(label="View User's Banner", url=banner.url, emoji="<:profile:913429678826606594>"))
      await ctx.reply(embed=embed, view=Google())
    elif banner == None:
      await ctx.reply(embed=embed)
  elif user != None: # If user was provided
    
    if user.bot == True: # If user is bot
      member1 = guild.get_member(user.id)
      author = guild.get_member(ctx.author.id)
            
      highestrole_color = member1.roles[-1].color
      
      embed = discord.Embed(description=f"**{member1.mention}** | **ID: `{member1.id}`**", color=member1.color)
      embed.set_author(name=f"{member1.name}#{member1.discriminator}", icon_url=member1.display_avatar.url)
      embed.set_thumbnail(url=member1.display_avatar.url)

      if member1.public_flags.staff:
          publicFlags.append("<:Discord_Staff:1083411067599859722> Discord Staff")
      if member1.public_flags.discord_certified_moderator:
          publicFlags.append("<:Discord_certified_moderator:908773478138794044> Discord Certified Moderator")
      if member1.public_flags.bug_hunter:
          publicFlags.append("<:Bug_Hunter:1083415473263226982> Bug Hunter")
      if member1.public_flags.bug_hunter_level_2:
          publicFlags.append("<:Bug_Hunter_level_2:1083412145552752711> Bug Hunter Lvl.2")
      if member1.public_flags.partner:
          publicFlags.append("<:Discord_Partner:1083416673735950386> Discord Partner")
      if member1.public_flags.verified_bot_developer:
          publicFlags.append("<:Verified_Bot_Developer:1083416957761626146>  Verified Bot Developer")
      if member1.public_flags.early_supporter:
          publicFlags.append("<:Early_Supporter:1083418251826044978> Early Supporter")
      if member1.public_flags.hypesquad:
          publicFlags.append("<:HypeSquad_Event:908773478260428810> Hypesquad Event")
      if member1.public_flags.hypesquad_balance:
          publicFlags.append("<:HypeSquad_Balance:1066677556851519530> Hypesquad Balance")
      if member1.public_flags.hypesquad_bravery:
          publicFlags.append("<:HypeSquad_Bravery:1066677280652398633> Hypesquad Bravery")
      if member1.public_flags.hypesquad_brilliance:
          publicFlags.append("<:HypeSquad_Brilliance:1066677440652517427> Hypesquad Brilliance")
      if member1.public_flags.verified_bot:
          publicFlags.append("<:verified_bot:908774786778402836> Verified Bot")
      var1 = "\n".join(publicFlags)
      

      
      
      
      roles = member1.roles[1:]
      for i in roles:
        #if i.id == 810934999703355402 or i.id == 810935095589863474:
        #  pass
        #else:
        rolelist.append(i.mention)
      rolelist.reverse()
      var2 = f"\n".join(rolelist)
      
      
      embed.add_field(name=f"**Joined**", value=f"<t:{int(member1.joined_at.timestamp())}:F>", inline=True)
      embed.add_field(name=f"**Created**", value=f"<t:{int(member1.created_at.timestamp())}:F>", inline=True)

      if member1.public_flags.value != 0:
        embed.add_field(name=f"**Badges [{len(publicFlags)}]**", value=f"{var1}", inline=False)
      
      embed.add_field(name=f"**Roles [{len(rolelist)}]**", value=f"{var2}", inline=False)
      
      
      fetchauthor = await bot.fetch_user(ctx.author.id)
      
      embed.set_footer(text=f"Author: {author.name}#{author.discriminator} | {author.id}", icon_url=fetchauthor.display_avatar.url)
          
      await ctx.reply(embed=embed)
    elif user.bot == False: # If user is not a bot
      
      checkmember = guild.get_member(user.id)
      if checkmember != None: # If member is in the server
        member2 = guild.get_member(user.id)
        memberfetch2 = await bot.fetch_user(user.id)
        author2 = guild.get_member(ctx.author.id)
        
        banner2 = memberfetch2.banner
        
        highestrole_color = member2.roles[-1].color

        embed1 = discord.Embed(description=f"**{member2.mention}** | **ID: `{member2.id}`**", color=highestrole_color)
        embed1.set_author(name=f"{member2.name}#{member2.discriminator}", icon_url=memberfetch2.display_avatar.url)
        embed1.set_thumbnail(url=memberfetch2.display_avatar.url)

        if member2.public_flags.staff:
          publicFlags.append("<:Discord_Staff:1083411067599859722> Discord Staff")
        if member2.public_flags.discord_certified_moderator:
          publicFlags.append("<:Discord_certified_moderator:908773478138794044> Discord Certified Moderator")
        if member2.public_flags.bug_hunter:
          publicFlags.append("<:Bug_Hunter:1083415473263226982> Bug Hunter")
        if member2.public_flags.bug_hunter_level_2:
          publicFlags.append("<:Bug_Hunter_level_2:1083412145552752711> Bug Hunter Lvl.2")
        if member2.public_flags.partner:
          publicFlags.append("<:Discord_Partner:1083416673735950386> Discord Partner")
        if member2.public_flags.verified_bot_developer:
          publicFlags.append("<:Verified_Bot_Developer:1083416957761626146>  Verified Bot Developer")
        if member2.public_flags.early_supporter:
          publicFlags.append("<:Early_Supporter:1083418251826044978> Early Supporter")
        if member2.public_flags.hypesquad:
          publicFlags.append("<:HypeSquad_Event:908773478260428810> Hypesquad Event")
        if member2.public_flags.hypesquad_balance:
          publicFlags.append("<:HypeSquad_Balance:1066677556851519530> Hypesquad Balance")
        if member2.public_flags.hypesquad_bravery:
          publicFlags.append("<:HypeSquad_Bravery:1066677280652398633> Hypesquad Bravery")
        if member2.public_flags.hypesquad_brilliance:
          publicFlags.append("<:HypeSquad_Brilliance:1066677440652517427> Hypesquad Brilliance")
        if member2.public_flags.verified_bot:
          publicFlags.append("<:verified_bot:908774786778402836> Verified Bot")
        var1 = "\n".join(publicFlags)
            
        
        
        roles = member2.roles[1:]
        for i in roles:
          #if i.id == 810934999703355402 or i.id == 810935095589863474:
          #  pass
          #else:
          rolelist.append(i.mention)
        rolelist.reverse()
        var2 = f"\n".join(rolelist)
        
        
        embed1.add_field(name=f"**Joined**", value=f"<t:{int(member2.joined_at.timestamp())}:F>", inline=True)
        embed1.add_field(name=f"**Created**", value=f"<t:{int(member2.created_at.timestamp())}:F>", inline=True)

        if member2.public_flags.value != 0:
          embed1.add_field(name=f"**Badges [{len(publicFlags)}]**", value=f"{var1}", inline=False)
        
        embed1.add_field(name=f"**Roles [{len(rolelist)}]**", value=f"{var2}", inline=False)
        
        
        fetchauthor = await bot.fetch_user(ctx.author.id)
                
        embed1.set_footer(text=f"Author: {author2.name}#{author2.discriminator} | {author2.id}", icon_url=fetchauthor.display_avatar.url)
        if banner2 != None:
          class Google1(discord.ui.View):
            def __init__(self):
              super().__init__(timeout=None)
              self.add_item(discord.ui.Button(label="View User's Banner", url=banner2.url, emoji="<:profile:913429678826606594>"))
          await ctx.reply(embed=embed1, view=Google1())
        elif banner2 == None:
          await ctx.reply(embed=embed1)
      elif checkmember == None: # If member is not in the server
        
        memberfetch2 = await bot.fetch_user(user.id)
        author2 = guild.get_member(ctx.author.id)
        
        banner2 = memberfetch2.banner
        
        embed1 = discord.Embed(description=f"**{memberfetch2.mention}** | **ID: `{memberfetch2.id}`**", color=memberfetch2.color)
        embed1.set_author(name=f"{memberfetch2.name}#{memberfetch2.discriminator}", icon_url=memberfetch2.display_avatar.url)
        embed1.set_thumbnail(url=memberfetch2.display_avatar.url)

        if memberfetch2.public_flags.staff:
          publicFlags.append("<:Discord_Staff:1083411067599859722> Discord Staff")
        if memberfetch2.public_flags.discord_certified_moderator:
          publicFlags.append("<:Discord_certified_moderator:908773478138794044> Discord Certified Moderator")
        if memberfetch2.public_flags.bug_hunter:
          publicFlags.append("<:Bug_Hunter:1083415473263226982> Bug Hunter")
        if memberfetch2.public_flags.bug_hunter_level_2:
          publicFlags.append("<:Bug_Hunter_level_2:1083412145552752711> Bug Hunter Lvl.2")
        if memberfetch2.public_flags.partner:
          publicFlags.append("<:Discord_Partner:1083416673735950386> Discord Partner")
        if memberfetch2.public_flags.verified_bot_developer:
          publicFlags.append("<:Verified_Bot_Developer:1083416957761626146>  Verified Bot Developer")
        if memberfetch2.public_flags.early_supporter:
          publicFlags.append("<:Early_Supporter:1083418251826044978> Early Supporter")
        if memberfetch2.public_flags.hypesquad:
          publicFlags.append("<:HypeSquad_Event:908773478260428810> Hypesquad Event")
        if memberfetch2.public_flags.hypesquad_balance:
          publicFlags.append("<:HypeSquad_Balance:1066677556851519530> Hypesquad Balance")
        if memberfetch2.public_flags.hypesquad_bravery:
          publicFlags.append("<:HypeSquad_Bravery:1066677280652398633> Hypesquad Bravery")
        if memberfetch2.public_flags.hypesquad_brilliance:
          publicFlags.append("<:HypeSquad_Brilliance:1066677440652517427> Hypesquad Brilliance")
        if memberfetch2.public_flags.verified_bot:
          publicFlags.append("<:verified_bot:908774786778402836> Verified Bot")
        var1 = "\n".join(publicFlags)
            

                        
        
        embed1.add_field(name=f"**Created**", value=f"<t:{int(memberfetch2.created_at.timestamp())}:F>", inline=True)

        if memberfetch2.public_flags.value != 0:
          embed1.add_field(name=f"**Badges [{len(publicFlags)}]**", value=f"{var1}", inline=False)        
        
        fetchauthor = await bot.fetch_user(ctx.author.id)
                
        embed1.set_footer(text=f"Author: {author2.name}#{author2.discriminator} | {author2.id}", icon_url=fetchauthor.display_avatar.url)
        if banner2 != None:
          class Google1(discord.ui.View):
            def __init__(self):
              super().__init__(timeout=None)
              self.add_item(discord.ui.Button(label="View User's Banner", url=banner2.url))
          await ctx.reply(embed=embed1, view=Google1())
        elif banner2 == None:
          await ctx.reply(embed=embed1)


class Tickets3(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Buy Subscription', style=discord.ButtonStyle.green, custom_id="create_ticket2", disabled=False)
  async def button_callback1(self, button, interaction):
      await interaction.response.send_message(content=f"**Preparing..**", ephemeral=True)

      key = PrivateKey() # create wallet
      wif = key.to_wif() # token to login to the wallet
      address = key.address # btc address




      g = bot.get_guild(GUILD_ID)
      users_oncooldown.append(interaction.user.id)        
      dbserver = bot.get_guild(DB_SERVERID)
      channels = dbserver.text_channels
      user_ids = []
      for i in channels:
        try:
          if i.id not in IGNORE_THESE:
            if i.name.split("-")[2] == "mm":
              userid_ticket = i.name.split('-')[0]
              user_ids.append( (i, int(userid_ticket)) )
        except Exception:
          pass

      has_ticket = False
      ticket_info = ""
      for i1 in user_ids:
        if i1[1] == interaction.user.id:
          has_ticket = True
          ticket_info = i1
          break
      if has_ticket == True:
        ticketdata = await ticket_info[0].history(limit=1, oldest_first=True).flatten();ticketdata=ast.literal_eval(ticketdata[0].content)
        try:
          users_oncooldown.remove(interaction.user.id)
        except ValueError:
          pass
        await interaction.edit_original_response(content=f"**You already have a ticket created!** -> <#{ticketdata['channel_id']}>")
        return

      if has_ticket == False:          
        await interaction.edit_original_response(content=f"**Creating ticket..**")
              
        category = bot.get_channel(SECOND_TICKETS_CAT)
        ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
        mmrole = interaction.guild.get_role(MMROLE_ID)
        #starter_role = interaction.guild.get_role(856694433712701460)

        dbchannel = bot.get_channel(MAIN_INFOID)
        maindata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();maindata_msg=maindata_msg[0]
        maindata = ast.literal_eval(maindata_msg.content)

        new_count = int(maindata['t_count'])+1
        maindata['t_count'] = new_count
        await maindata_msg.edit(maindata)

        newvar = str(new_count)
        overwrites = {
          interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
          interaction.user: discord.PermissionOverwrite(send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True),
          mmrole: discord.PermissionOverwrite(send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True, manage_messages=True)
        }
        channel = await interaction.guild.create_text_channel(f"subscription {interaction.user.name} {newvar}", category=category, overwrites=overwrites)
        await interaction.edit_original_response(content=f"**Ticket Created!** -> {channel.mention}")

        dbchannel = await dbserver.create_text_channel(name=f"{interaction.user.id}-{channel.id}-mm")
        await channel.edit(topic=dbchannel.id)
        dbdata = {
          "channel_id": channel.id,
          "channel_owner_id": interaction.user.id,
          "closed_msg_id": 0,
          "t_status": "Open",
          "added_users": [ {"user_id": interaction.user.id} ]
        }
        await dbchannel.send(f"{dbdata}")

        con,cur = openCON()
        cur.execute("INSERT INTO btc_incoming (crypto_address, crypto_wif, channelID, channel_owner_id) VALUES (%s, %s, %s, %s)", (address, wif, channel.id, interaction.user.id))
        con.commit()
        closeCON(cur,con)


        try:
          users_oncooldown.remove(interaction.user.id)
        except ValueError:
          pass
        logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{channel.name}** | ID: {channel.id}\nAction: **Created Ticket**", color=0x57f287)
        logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        msgembed = discord.Embed(title=f"Subsciption Order", description="Follow the bots **steps** so that you can receive the `Subscriber role`\n・What **subscription** would you like\n🚨・As of now we **only** accept **BTC**", color=maincolor)
        msgembed.set_footer(text=f"{g.name} | {g.id}")
        msgembed.set_thumbnail(url=interaction.user.display_avatar)
        await channel.send(f"Hi, {interaction.user.mention}, {mmrole.mention}", embed=msgembed, view=Del())

        await asyncio.sleep(2)
        choice = discord.Embed(title=f"What subscription would you like?", description=f"・Click the **correct** button for which subscription you would like to buy.", color=nocolor)
        await channel.send(embed=choice, view=Subsription())



class Subsription(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Normal', style=discord.ButtonStyle.green, custom_id="normalesubscription", disabled=False)
  async def button_callback1(self, button, interaction):
    await interaction.response.defer()
    
    g = bot.get_guild(GUILD_ID)
    n = discord.Embed(title=f"You have chosen a `Normal Subscription`", description=f"・Choose which **payment** you are paying with. Click to reveal the payment **address**", color=nocolor)
    n.set_thumbnail(url=interaction.user.display_avatar)   
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    await interaction.channel.send(embed=n, view=crypto())

    con,cur = openCON()
    cur.execute(f"SELECT * FROM btc_incoming WHERE channelID='{interaction.channel.id}'")
    resSQL = cur.fetchall()[0]
    channelID = resSQL['channelID']

    #response = requests.get('https://api.coinmarketcap.com/v1/ticker/bitcoin/')
    #data = response.json()
    #btc_price = float(data[0]['price_usd'])
    btc_price = float(requests.get('https://blockchain.info/ticker').json()['USD']['last'])

    # Convert USD to BTC
    amount_usd = 5
    btcp2 = round(amount_usd / btc_price, 8)

    print(btcp2)

    cur.execute(f"UPDATE btc_incoming SET btc_amount='{btcp2}' WHERE channelID='{interaction.channel.id}'")
    cur.execute(f"UPDATE btc_incoming SET usd_amount='5' WHERE channelID='{interaction.channel.id}'")
    con.commit()
     
    await interaction.channel.edit(name=f"Normal-{interaction.user}")

  
  @discord.ui.button(row=0, label='Premium', style=discord.ButtonStyle.green, custom_id="premiumsubscription", disabled=False)
  async def button_callback2(self, button, interaction):
    await interaction.response.defer()
    g = bot.get_guild(GUILD_ID)
    n = discord.Embed(title=f"You have chosen a `Premium Subscription`", description=f"・Choose which **payment** you are paying with. Click to reveal the payment **address**", color=nocolor)
    n.set_thumbnail(url=interaction.user.display_avatar)
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    await interaction.channel.send(embed=n, view=crypto2())
    con,cur = openCON()
    cur.execute(f"SELECT * FROM btc_incoming WHERE channelID='{interaction.channel.id}'")
    resSQL = cur.fetchall()[0]
    channelID = resSQL['channelID']

    #response = requests.get('https://api.coinmarketcap.com/v1/ticker/bitcoin/')
    #data = response.json()
    #btc_price = float(data[0]['price_usd'])
    btc_price = float(requests.get('https://blockchain.info/ticker').json()['USD']['last'])

    # Convert USD to BTC
    amount_usd = 7
    btcp2 = round(amount_usd / btc_price, 8)

    print(btcp2)

    cur.execute(f"UPDATE btc_incoming SET btc_amount='{btcp2}' WHERE channelID='{interaction.channel.id}'")
    cur.execute(f"UPDATE btc_incoming SET usd_amount='7' WHERE channelID='{interaction.channel.id}'")
    con.commit()
     
    await interaction.channel.edit(name=f"Premium-{interaction.user}")





class Del(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Delete ticket', style=discord.ButtonStyle.red, custom_id="deleteticket2", disabled=False)
  async def button_callback1(self, button, interaction):
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    transcripts = bot.get_channel(SECOND_TRANSCRIPT_ID)
    loading_embed = discord.Embed(color = 0xffffff)
    loading_embed.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1 ")
    ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)

    try:
      await interaction.response.defer()
    except NotFound:
      pass

    dbchannel_id = int(interaction.channel.topic)
    dbchannel = bot.get_channel(dbchannel_id)
    ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
    ticketdata = ast.literal_eval(ticketdata_msg.content)

    Status = True
    if str(ticketdata['t_status']) == "Delete":
      await interaction.channel.send(f"*{interaction.user.mention} The ticket is already being deleted!*")
      Status = False
      return
    if Status == True:
      ticketdata['t_status'] = "Delete"
      await ticketdata_msg.edit(ticketdata)
      await interaction.channel.send(embed=discord.Embed(description=f'**Deleting** this ticket', color=nocolor))
      users={}
      transcript = await chat_exporter.export(channel=interaction.channel, limit=None, tz_info="Asia/Qatar")
      if transcript is None:
        return
      transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{interaction.channel.name}.html")
      transcriptembed = discord.Embed(color=0x1EC45C)
      transcriptembed.add_field(name="Author", value=f"{interaction.user.mention} | {interaction.user.id}", inline=True)
      transcriptembed.add_field(name="Ticket", value=f"{interaction.channel.name} | {interaction.channel_id}", inline=True)
      transcriptembed.add_field(name="Category", value=f"{interaction.channel.category.name} | {interaction.channel.category.id}", inline=True)
      mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
      attachment = mess.attachments[0]
      messages = await interaction.channel.history(limit=None).flatten()
      user_string,user_transcript_string="",""
      for msg in messages[::1]:
          if msg.author.id in users.keys():
            users[msg.author.id]+=1
          else:
            users[msg.author.id]=1
      b = sorted(users.items(), key=lambda x: x[1], reverse=True)
      try:
        for k in b:
          user = await bot.fetch_user(int(k[0]))
          user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
      except NotFound:
        pass
      await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
      await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
      await interaction.message.delete()
      msg = await interaction.channel.send(embed=loading_embed)
      logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{interaction.channel.name}** | ID: {interaction.channel_id}\nAction: **Deleted Ticket**", color=0xed4245)
      logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
      await ticketlogs.send(embed=logembed)
      await interaction.channel.delete()




class Closed_Msgs2(discord.ui.View):
  def __init__(self):
    super().__init__(timeout=None)
  @discord.ui.button(row=0, label='Delete ticket', style=discord.ButtonStyle.red, custom_id="deleteticket", disabled=False, emoji="<a:No:914566121460486184>")
  async def button_callback1(self, button, interaction):
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    transcripts = bot.get_channel(SECOND_TRANSCRIPT_ID)
    loading_embed = discord.Embed(color = 0xffffff)
    loading_embed.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1 ")
    ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)

    try:
      await interaction.response.defer()
    except NotFound:
      pass

    dbchannel_id = int(interaction.channel.topic)
    dbchannel = bot.get_channel(dbchannel_id)
    ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
    ticketdata = ast.literal_eval(ticketdata_msg.content)

    Status = True
    if str(ticketdata['t_status']) == "Delete":
      await interaction.channel.send(f"*{interaction.user.mention} The ticket is already being deleted!*")
      Status = False
      return
    if Status == True:
      ticketdata['t_status'] = "Delete"
      await ticketdata_msg.edit(ticketdata)
      await interaction.channel.send(embed=discord.Embed(description=f'Deleting this ticket..', color=0x303135))
      users={}
      transcript = await chat_exporter.export(channel=interaction.channel, limit=None, tz_info="Asia/Qatar")
      if transcript is None:
        return
      transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{interaction.channel.name}.html")
      transcriptembed = discord.Embed(color=0x1EC45C)
      transcriptembed.add_field(name="Author", value=f"{interaction.user.mention} | {interaction.user.id}", inline=True)
      transcriptembed.add_field(name="Ticket", value=f"{interaction.channel.name} | {interaction.channel_id}", inline=True)
      transcriptembed.add_field(name="Category", value=f"{interaction.channel.category.name} | {interaction.channel.category.id}", inline=True)
      mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
      attachment = mess.attachments[0]
      messages = await interaction.channel.history(limit=None).flatten()
      user_string,user_transcript_string="",""
      for msg in messages[::1]:
          if msg.author.id in users.keys():
            users[msg.author.id]+=1
          else:
            users[msg.author.id]=1
      b = sorted(users.items(), key=lambda x: x[1], reverse=True)
      try:
        for k in b:
          user = await bot.fetch_user(int(k[0]))
          user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
      except NotFound:
        pass
      await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
      await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
      await interaction.message.delete()
      msg = await interaction.channel.send(embed=loading_embed)
      logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{interaction.channel.name}** | ID: {interaction.channel_id}\nAction: **Deleted Ticket**", color=0xed4245)
      logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
      await ticketlogs.send(embed=logembed)
      await interaction.channel.delete()

  @discord.ui.button(row=0, label='Open ticket', style=discord.ButtonStyle.grey, custom_id="reopenticket", disabled=False, emoji="<:aero_unlock:914566214859255879>")
  async def button_callback2(self, button, interaction):
    try:
      await interaction.response.defer()
    except NotFound:
      pass

    ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)

    dbchannel_id = int(interaction.channel.topic)
    dbchannel = bot.get_channel(dbchannel_id)
    ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
    ticketdata = ast.literal_eval(ticketdata_msg.content)

    cat = bot.get_channel(SECOND_TICKETS_CAT)
    try:
      closed_msg = await interaction.channel.fetch_message(int(ticketdata['closed_msg_id']))
      await closed_msg.delete()
    except NotFound:
      pass
    await interaction.channel.edit(category=cat)
    for y in ticketdata['added_users']:
      users = interaction.guild.get_member(int(y['user_id']))
      await interaction.channel.set_permissions(users, send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True)
    await interaction.channel.send(f"*{interaction.user.mention} Reopened the ticket*")
    logembed = discord.Embed(description=f"Author: **{interaction.user.name}#{interaction.user.discriminator}** | ID: {interaction.user.id}\nTicket: **{interaction.channel.name}** | ID: {interaction.channel_id}\nAction: **Reopened Ticket**", color=0x29B5F6)
    logembed.set_author(name=f"{interaction.user.name}#{interaction.user.discriminator}", icon_url=f"{interaction.user.display_avatar.url}")
    await ticketlogs.send(embed=logembed)
    ticketdata['t_status'] = "Open"
    ticketdata['closed_msg_id'] = 0
    await ticketdata_msg.edit(ticketdata)
  @discord.ui.button(row=0, label='﹒save transcript', style=discord.ButtonStyle.blurple, custom_id="savets", disabled=False, emoji="<:savets:914566985327726614>")
  async def button_callback3(self, button, interaction):
    for child in self.children:
      child.disabled = True
    await interaction.message.edit(view=self)
    transcripts = bot.get_channel(SECOND_TRANSCRIPT_ID)
    loading_embed = discord.Embed(color = 0xffffff)
    loading_embed.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1")
    users={}
    await interaction.response.send_message(content=f"{interaction.user.mention}", embed=loading_embed, ephemeral=False)
    transcript = await chat_exporter.export(channel=interaction.channel, limit=None, tz_info="Asia/Qatar")
    if transcript is None:
      return
    transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{interaction.channel.name}.html")
    transcriptembed = discord.Embed(color=0x1EC45C)
    transcriptembed.add_field(name="Author", value=f"{interaction.user.mention} | {interaction.user.id}", inline=True)
    transcriptembed.add_field(name="Ticket", value=f"{interaction.channel.name} | {interaction.channel_id}", inline=True)
    transcriptembed.add_field(name="Category", value=f"{interaction.channel.category.name} | {interaction.channel.category.id}", inline=True)
    mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
    attachment = mess.attachments[0]
    messages = await interaction.channel.history(limit=None).flatten()
    user_string,user_transcript_string="",""
    for msge in messages[::1]:
        if msge.author.id in users.keys():
          users[msge.author.id]+=1
        else:
          users[msge.author.id]=1
    b = sorted(users.items(), key=lambda x: x[1], reverse=True)
    try:
      for k in b:
        user = await bot.fetch_user(int(k[0]))
        user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
    except NotFound:
      pass
    await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
    await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
    loading_embed1 = discord.Embed(description=f"**Transcript was saved in <#{SECOND_TICKETLOGS_ID}>**",color = 0xffffff)
    await interaction.edit_original_response(content=f"{interaction.user.mention}", embed=loading_embed1)
    await interaction.message.edit(view=Closed_Msgs())



@bot.command(aliases=['del2'])
@commands.cooldown(1, 10, commands.BucketType.channel)
async def delete2(ctx):
  cates = [SECOND_TICKETS_CAT, CLOSED_CATEGORY_ID]
  if ctx.channel.category.id in cates:
    rolereq = ctx.guild.get_role(MMROLE_ID)
    if (rolereq in ctx.author.roles):
      users={}
      ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
      transcripts = bot.get_channel(SECOND_TRANSCRIPT_ID)

      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket!")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket!")

      Status = True
      transcript = await chat_exporter.export(channel=ctx.channel, limit=None, tz_info="Asia/Singapore")
      if str(ticketdata['t_status']) == "Delete":
        await ctx.reply("This ticket is already being deleted!")
        Status = False
        return
      if Status == True:
        msg1 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **5** sconds', color=nocolor)
        a = await ctx.channel.send(embed=msg1)
        await asyncio.sleep(1)
        msg2 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **4** seconds', color=nocolor)
        await a.edit(embed=msg2)
        await asyncio.sleep(1)
        msg3 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **3** seconds', color=nocolor)
        await a.edit(embed=msg3)
        await asyncio.sleep(1)
        msg4 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **2** seconds', color=nocolor)
        await a.edit(embed=msg4)
        await asyncio.sleep(1)
        msg5 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **1** seconds', color=nocolor)
        await a.edit(embed=msg5)
        await asyncio.sleep(1)
        msg6 = discord.Embed(description=f'<a:Discord_Loading:1066670467424976967> Deleting this ticket in **0** seconds', color=nocolor)
        await a.edit(embed=msg6)

        
        
        ticketdata['t_status'] = "Delete"
        await ticketdata_msg.edit(ticketdata)
        await ctx.message.delete()
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Deleted Ticket**", color=0xed4245)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        if transcript is None:
          return
        transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{ctx.channel.name}.html")
        transcriptembed = discord.Embed(color=0x1EC45C)
        transcriptembed.add_field(name="Author", value=f"{ctx.author.mention} | {ctx.author.id}", inline=True)
        transcriptembed.add_field(name="Ticket", value=f"{ctx.channel.name} | {ctx.channel.id}", inline=True)
        transcriptembed.add_field(name="Category", value=f"{ctx.channel.category.name} | {ctx.channel.category.id}", inline=True)
        mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
        attachment = mess.attachments[0]
        messages = await ctx.channel.history(limit=None).flatten()
        for msg in messages[::1]:
            if msg.author.id in users.keys():
              users[msg.author.id]+=1
            else:
              users[msg.author.id]=1
        user_string, user_transcript_string="",""
        b = sorted(users.items(), key=lambda x: x[1], reverse=True)
        try:
          for k in b:
            user = await bot.fetch_user(int(k[0]))
            user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
        except NotFound:
          pass
        await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
        await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
        await ctx.channel.delete()



@bot.command()
async def transcript2(ctx):
  users={}
  rolereq = ctx.guild.get_role(MMROLE_ID)
  ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
  transcripts = bot.get_channel(SECOND_TRANSCRIPT_ID)
  loading_embed1 = discord.Embed(color = 0xffffff)
  loading_embed1.set_author(name="Loading Chat, Users, Messages and Time!", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1 ")
  if (rolereq in ctx.author.roles):
    cates = [SECOND_TICKETS_CAT, CLOSED_CATEGORY_ID, 941671438304301116, 995691309601914910]
    if (ctx.channel.category.id in cates):
      msg = await ctx.reply(embed=loading_embed1)
      transcript = await chat_exporter.export(channel=ctx.channel, limit=None, tz_info="Asia/Qatar")
      if transcript is None:
        return
      transcript_file = discord.File(io.BytesIO(transcript.encode()), filename=f"transcript-{ctx.channel.name}.html")
      transcriptembed = discord.Embed(color=0x1EC45C)
      transcriptembed.add_field(name="Author", value=f"{ctx.author.mention} | {ctx.author.id}", inline=True)
      transcriptembed.add_field(name="Ticket", value=f"{ctx.channel.name} | {ctx.channel.id}", inline=True)
      transcriptembed.add_field(name="Category", value=f"{ctx.channel.category.name} | {ctx.channel.category.id}", inline=True)
      mess = await transcripts.send(embed=transcriptembed, file=transcript_file)
      attachment = mess.attachments[0]
      messages = await ctx.channel.history(limit=None).flatten()
      for msge in messages[::1]:
          if msge.author.id in users.keys():
            users[msge.author.id]+=1
          else:
            users[msge.author.id]=1
      user_string,user_transcript_string="",""
      b = sorted(users.items(), key=lambda x: x[1], reverse=True)
      try:
        for k in b:
          user = await bot.fetch_user(int(k[0]))
          user_string+=f"{k[1]} | {user.mention} | {user.name}#{user.discriminator}\n"
      except NotFound:
        pass
      await mess.edit(embed=transcriptembed.add_field(name="**Direct Transcript**", value=f"[Direct Transcript](https://tickettool.xyz/direct?url={attachment.url})", inline=True))
      await mess.edit(embed=transcriptembed.add_field(name="**Users in transcript**", value=f"{user_string}", inline=True))
      loading_embed = discord.Embed(description=f"**Transcript was saved in <#{SECOND_TICKETLOGS_ID}>**",color = 0xffffff)
      await msg.edit(embed=loading_embed)
      #await msg.edit(embed=discord.Embed.set_author(name=f"**Transcript was saved in <#886037854902444073>**"))


@bot.command()
@commands.has_role(MMROLE_ID)
async def rename2(ctx, *args):
  #rolereq = ctx.guild.get_role(MMROLE_ID)
  #if (rolereq in ctx.author.roles):
  cates = [SECOND_TICKETS_CAT, CLOSED_CATEGORY_ID, 941671438304301116, 995691309601914910]
  if ctx.channel.category.id in cates:
    ents = []
    async for entry in ctx.guild.audit_logs(limit=200, user=bot.user, action=discord.AuditLogAction.channel_update, oldest_first=False):
      if (entry.created_at.timestamp()) > (datetime.now()-timedelta(minutes=10)).timestamp():
        if entry.target.id == ctx.channel.id:
          ents.append(entry)
    if len(ents) == 2:
      past = ents[0].created_at
      date = past + timedelta(minutes=10)
      await ctx.reply(f"> Ratelimit triggered, try again **<t:{int(date.timestamp())}:R>**")
      return
    ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
    orgname = ctx.channel.name
    neme = ' '.join(args)
    await ctx.channel.edit(name=f"{neme}")
    await asyncio.sleep(1)
    newname = ctx.channel.name
    await ctx.channel.send(embed=discord.Embed(description=f"***{ctx.author.mention} renamed the ticket***\n***> `{orgname}` -> `{newname}`***", color=0x57f287))
    logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Renamed Ticket**", color=0x66BB6A)
    logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
    await ticketlogs.send(embed=logembed)
    await ctx.delete()


@bot.command()
@commands.cooldown(1, 10, commands.BucketType.channel)
async def close2(ctx):
  rolereq = ctx.guild.get_role(MMROLE_ID)
  closedcategory = bot.get_channel(CLOSED_CATEGORY_ID)
  if rolereq in ctx.author.roles:
    cates = [SECOND_TICKETS_CAT, CLOSED_CATEGORY_ID, 941671438304301116, 995691309601914910]
    if (ctx.channel.category.id in cates):
      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket.")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket.")

      Toggle = True
      if str(ticketdata['t_status']) == "Closed" or str(ticketdata['t_status']) == "Delete":
        await ctx.reply("*Ticket is already closed!*")
        Toggle = False
        return
      if Toggle == True:        
        await ctx.message.delete()
        ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
        loading_embed = discord.Embed(color = 0xffffff)
        loading_embed.set_author(name="Gathering Info..", icon_url="https://cdn.discordapp.com/emojis/806591946730504212.gif?v=1")
        msg = await ctx.send(embed=loading_embed)
        for i in ctx.channel.overwrites:
          if type(i) == discord.member.Member:
            if rolereq not in i.roles:
              if rolereq in ctx.author.roles:
                await ctx.channel.set_permissions(i, overwrite=None)
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Closed Ticket**", color=0xFFEE58)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        view = Closed_Msgs2()
        await msg.delete()
        msg1 = await ctx.send(embed=discord.Embed(description=f"***{ctx.author.mention} closed the ticket***", color=0xFFEE58), view=view)
        ticketdata['t_status'] = "Closed"
        ticketdata['closed_msg_id'] = msg1.id
        await ticketdata_msg.edit(ticketdata)

        tname = dbchannel.name.split("-")
        tname[0] = "0"
        tname = "-".join(tname)
        await dbchannel.edit(name=tname)

        await ctx.channel.edit(category=closedcategory)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.channel)
async def reopen2(ctx):
  rolereq = ctx.guild.get_role(MMROLE_ID)
  guild = bot.get_guild(GUILD_ID)
  cat = bot.get_channel(SECOND_TICKETS_CAT)
  ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
  if rolereq in ctx.author.roles:
    if (ctx.channel.category.id == SECOND_TICKETS_CAT) or (ctx.channel.category.id == CLOSED_CATEGORY_ID) or ctx.channel.category.id == 941671438304301116:
      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket.")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket.")
      
      Toggle = True
            
      if str(ticketdata['t_status']) == "Open":
        await ctx.reply("*Ticket is not closed!*")
        Toggle = False
        return
      if Toggle == True:
        try:
          closed_msg = await ctx.channel.fetch_message(int(ticketdata['closed_msg_id']))
          await closed_msg.delete()
        except NotFound:
          pass
        for y in ticketdata['added_users']:
          users = guild.get_member(int(y['user_id']))
          await ctx.channel.set_permissions(users, send_messages=True, view_channel=True, attach_files=True, embed_links=True, read_message_history=True)
        await ctx.channel.edit(category=cat)
        await ctx.reply("*Reopened the ticket.*")
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Reopened Ticket**", color=0x29B5F6)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        ticketdata['t_status'] = "Open"
        ticketdata['closed_msg_id'] = 0
        await ticketdata_msg.edit(ticketdata)


@bot.command()
async def remove2(ctx, user : discord.Member):
  rolereq = ctx.guild.get_role(MMROLE_ID)
  ticketlogs = bot.get_channel(SECOND_TICKETLOGS_ID)
  if rolereq in ctx.author.roles:
    cates = [SECOND_TICKETS_CAT, 941671438304301116, 995691309601914910]
    if ctx.channel.category.id in cates:
      try:
        dbchannel_id = int(ctx.channel.topic)
      except Exception:
        return await ctx.reply("This channel isn't a ticket.")
      dbchannel = bot.get_channel(dbchannel_id)
      ticketdata_msg = await dbchannel.history(limit=1, oldest_first=True).flatten();ticketdata_msg=ticketdata_msg[0]
      ticketdata = ast.literal_eval(ticketdata_msg.content)
      if len(ticketdata) == 0:
        return await ctx.reply("This channel isn't a ticket.")

      if rolereq in user.roles:
        return await ctx.reply("BRO! Why are you trying to remove your crew mate 😭")

      Toggle = True
      if str(ticketdata['t_status']) == "Closed" or str(ticketdata['t_status']) == "Delete":
        await ctx.reply("You can't use this while the ticket is closed!")
        Toggle = False
        return
      if Toggle == True:
        await ctx.message.channel.set_permissions(user, send_messages=False, view_channel=False, attach_files=False, embed_links=False, read_message_history=False)
        await ctx.send(f"{user.mention}", embed=discord.Embed(description=f'***{user.mention} was removed from the ticket {ctx.channel.mention}***', color=0xed4245))
        logembed = discord.Embed(description=f"Author: **{ctx.author.name}#{ctx.author.discriminator}** | ID: {ctx.author.id}\nTicket: **{ctx.channel.name}** | ID: {ctx.channel.id}\nAction: **Removed {user.name}#{user.discriminator} | ID: {user.id}**", color=0xed4245)
        logembed.set_author(name=f"{ctx.author.name}#{ctx.author.discriminator}", icon_url=f"{ctx.author.display_avatar.url}")
        await ticketlogs.send(embed=logembed)
        ticketdata['added_users'].remove({"user_id": user.id})
        await ticketdata_msg.edit(ticketdata)
        tname = dbchannel.name.split("-")
        if int(tname[0]) == user.id:
          tname[0] = "0"
          tname = "-".join(tname)
          await dbchannel.edit(name=tname)

@remove.error
async def remove_error(ctx, error):
  if isinstance(error, commands.MissingRequiredArgument):
    await ctx.reply(embed=discord.Embed(description=f"***User is missing!***\n***Usage: `{PREFIX}remove @user` or `{PREFIX}remove userID`***", color=0xed4245))
  if isinstance(error, commands.MemberNotFound):
    await ctx.reply(embed=discord.Embed(description="***User wasn't found!***", color=0xed4245))

@bot.event
async def on_guild_channel_delete(channel):
  if channel.guild.id == GUILD_ID:
    try:
      if (channel.category.id == SECOND_TICKETS_CAT) or (channel.category.id == CLOSED_CATEGORY_ID) or channel.category.id == 941671438304301116:
        dbserver = bot.get_guild(DB_SERVERID)
        channels = dbserver.text_channels
        for i in channels:
          try:
            if i.id not in IGNORE_THESE:
              cid = i.name.split('-')[1]
              if int(cid) == channel.id:
                await i.delete()
                break
          except IndexError:
            pass
          except ValueError:
            pass
    except AttributeError:
      pass
  if (channel.category.id == 1092356760427307078):
    con,cur = openCON()
    cur.execute(f"DELETE FROM btc_incoming WHERE channelID='{channel.id}'")
    con.commit()
    closeCON(cur,con)


@bot.command()
async def panel2(ctx):
  if ctx.author.id == 1037772222145765406:
    embed = discord.Embed(title=f"Subscription Order", description=f"💰・Order a **bot subscription** here:", color=maincolor)
    embed.add_field(name=f"Terms of Use", value=f"・You are **required** to pay for the bot\n・Do not open a ticket for **no reason**\n・Make sure you **know** what payment you will be providing")
    embed.add_field(name=f"Availability", value=f"<:1green:1092126626696937642> **Green Button** - Available\n<:1red:1092126662927327252> **Red Button** - Unavailable\n<:1white:1092126745953566760> **Grey Button** - Depreciated")
    embed.add_field(name=f"Buy a Subscription", value=f"・**Normal** subscriber price: `$5`\n・**Premium** subscriber rates: `$7`\n\n **Normal Subscriber Receives**:\n<:arrow:1092190270801592430> 0-4 servers\n<:arrow:1092190270801592430> Advertisement changes **2 days**\n\n**Premium Subsriber Receives**:\n<:arrow:1092190270801592430> 0-8 servers\n<:arrow:1092190270801592430> Advertisement changes **every day**")
    embed.set_thumbnail(url='https://media.discordapp.net/attachments/914973823810555964/937077923947610152/IMG_7351.png')
    await ctx.send(embed=embed, view=Tickets3())



@bot.command()
async def sale(ctx):
    response = requests.get('https://api.rbxflip.com/roblox/sales/recent')
    data = response.json()

    # Loop through the items in the list and create an embed for each sale
    for sale in data['data']:
        item_data = sale.get('item', None)
        if item_data and 'name' in item_data and 'price' in sale:
            embed = discord.Embed(title=item_data['name'], color=0xff0000)
            embed.add_field(name='Price', value='{} R$ ({} USD)'.format(sale['price'], sale['usd']), inline=False)
            if 'thumbnailUrl' in item_data:
                embed.set_thumbnail(url=item_data['thumbnailUrl'])
            await ctx.send(embed=embed)




bot.run(TOKEN)
