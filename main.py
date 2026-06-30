import os
import random
import asyncio
from datetime import datetime
from threading import Thread  # 追加：Webサーバーを別スレッドで動かすため
from flask import Flask        # 追加：Render用の軽量Webサーバー
import discord
from discord.ext import commands

# --- Renderのデプロイエラーを回避するためのWebサーバー設定 ---
app = Flask('')

@app.route('/')
def home():
    return "Bot is running!"

def run():
    # Renderが指定するポート（デフォルトは10000）で簡易Webページを開く
    port = int(os.getenv("PORT", 10000))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    """Botとは別にバックグラウンドでWebサーバーを動かす関数"""
    t = Thread(target=run)
    t.start()
# --------------------------------------------------------

# インテントの設定
intents = discord.Intents.default()
intents.message_content = True
intents.members = True 

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"ログインしました: {bot.user}")
    print("Botは現在稼働中です！")

# 特定のキーワードに反応する自動応答
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if message.content in ["こんにちわ", "こんにちは"]:
        await message.channel.send(f"こんにちは、{message.author.display_name}さん！")

    await bot.process_commands(message)


# --- コマンド一覧 ---

@bot.command(name="ping")
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f"🏓 Pong! 応答速度: {latency}ms")

@bot.command(name="hello")
async def hello(ctx):
    await ctx.send(f"こんにちは、{ctx.author.display_name}さん！")

@bot.command(name="roll")
async def roll(ctx):
    result = random.randint(1, 6)
    await ctx.send(f"🎲 さいころを振りました！結果: **{result}**")

@bot.command(name="coin")
async def coin(ctx):
    result = random.choice(["表", "裏"])
    await ctx.send(f"🪙 コイントスの結果: **{result}**")

@bot.command(name="omikuji")
async def omikuji(ctx):
    fortunes = ["大吉 🌟", "中吉 ☀️", "小吉 🌤️", "吉 ☁️", "末吉 🌥️", "凶 🌧️", "大凶 🌩️"]
    await ctx.send(f"{ctx.author.display_name}さんの運勢は... **{random.choice(fortunes)}**！")

@bot.command(name="echo")
async def echo(ctx, *, message: str):
    await ctx.send(message)

@bot.command(name="add")
async def add(ctx, a: int, b: int):
    await ctx.send(f"🧮 {a} + {b} = **{a + b}**")

@bot.command(name="choose")
async def choose(ctx, *choices: str):
    if not choices:
        await ctx.send("選択肢を空白区切りで入力してください！")
        return
    await ctx.send(f"🤔 私が選んだのは... **{random.choice(choices)}**")

@bot.command(name="avatar")
async def avatar(ctx, member: discord.Member = None):
    member = member or ctx.author
    await ctx.send(member.display_avatar.url)

@bot.command(name="serverinfo")
async def serverinfo(ctx):
    guild = ctx.guild
    embed = discord.Embed(title=f"{guild.name} の情報", color=discord.Color.blue())
    embed.add_field(name="サーバーID", value=guild.id, inline=False)
    embed.add_field(name="メンバー数", value=f"{guild.member_count}人", inline=False)
    embed.add_field(name="作成日", value=guild.created_at.strftime("%Y/%m/%d %H:%M:%S"), inline=False)
    await ctx.send(embed=embed)

@bot.command(name="userinfo")
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"{member.display_name} の情報", color=member.color)
    embed.add_field(name="アカウント作成日", value=member.created_at.strftime("%Y/%m/%d"), inline=False)
    embed.add_field(name="サーバー参加日", value=member.joined_at.strftime("%Y/%m/%d"), inline=False)
    embed.set_thumbnail(url=member.display_avatar.url)
    await ctx.send(embed=embed)

@bot.command(name="time")
async def show_time(ctx):
    now = datetime.now().strftime("%Y年%m月%d日 %H時%M分%S秒")
    await ctx.send(f"🕒 現在の時刻: {now}")

@bot.command(name="timer")
async def timer(ctx, seconds: int):
    if seconds > 300:
        await ctx.send("タイマーは300秒（5分）以下に設定してください。")
        return
    await ctx.send(f"⏱️ {seconds}秒のタイマーをセットしました！")
    await asyncio.sleep(seconds)
    await ctx.send(f"⏰ {ctx.author.mention} 時間です！")

@bot.command(name="rps")
async def rps(ctx, user_hand: str):
    hands = {"ぐー": "✊", "ちょき": "✌️", "ぱー": "✋"}
    if user_hand not in hands:
        await ctx.send("「ぐー」「ちょき」「ぱー」のいずれかを入力してください！")
        return
    
    bot_hand = random.choice(list(hands.keys()))
    
    result_text = ""
    if user_hand == bot_hand:
        result_text = "引き分け！"
    elif (user_hand == "ぐー" and bot_hand == "ちょき") or \
         (user_hand == "ちょき" and bot_hand == "ぱー") or \
         (user_hand == "ぱー" and bot_hand == "ぐー"):
        result_text = "あなたの勝ち！🎉"
    else:
        result_text = "私の勝ち！😈"

    await ctx.send(f"あなた: {hands[user_hand]} vs 私: {hands[bot_hand]}\n結果: **{result_text}**")

@bot.command(name="clear")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🗑️ {len(deleted) - 1}件のメッセージを削除しました。", delete_after=3.0)

@clear.error
async def clear_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ このコマンドを実行する権限（メッセージの管理）がありません。")

# Renderの環境変数からTokenを読み込む
TOKEN = os.getenv("DISCORD_TOKEN")
if TOKEN is None:
    print("エラー: DISCORD_TOKENが設定されていません。")
else:
    keep_alive()  # Webサーバーを起動
    bot.run(TOKEN)
