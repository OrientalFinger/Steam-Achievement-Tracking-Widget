import sys

import requests
import json
import time
import datetime












def vdf_parse(steam_config_file, config):
    line = " "
    while line:
        line = steam_config_file.readline()
        if not line or line.strip() == "}":
            return config
        line_elements = line.strip().split("\"")
        if len(line_elements) == 3:
            key = line_elements[1]
            steam_config_file.readline()  # skip '{'
            config[key] = vdf_parse(steam_config_file, {})
        else:
            config[line_elements[1]] = line_elements[3]
    return config

def UpdateWidget():
    envFile = open("/home/orientalfinger/PyCharmMiscProject/config.env")
    print("Code running at", datetime.datetime.now())
    envData = envFile.read()
    envData = json.loads(envData)
    STEAM_API_KEY = envData["STEAM_API_KEY"]
    DISCORD_API_KEY = envData["DISCORD_API_KEY"]
    STEAM_USER_ID = envData["STEAM_USER_ID"]
    DISCORD_APP_ID = envData["DISCORD_APP_ID"]
    DISCORD_USER_ID = envData["DISCORD_USER_ID"]
    config_file = envData["config_file"]

    GameID = 0
    total_achievements = 0
    achievements_completed = 0

    if __name__ == "__main__":
        STEAM_ROOT = "/home/strider/Steam/"
        with open(config_file, "r") as steam_config_file:
            config = vdf_parse(steam_config_file, {})
        #print(json.dumps(config, indent=2))

    highestnumber = 0

    for item in config["UserLocalConfigStore"]["Software"]["Valve"]["Steam"]["apps"]:
        #print(item)
        if not("LastPlayed" in config["UserLocalConfigStore"]["Software"]["Valve"]["Steam"]["apps"][item]):
            continue
        value = int(config["UserLocalConfigStore"]["Software"]["Valve"]["Steam"]["apps"][item]["LastPlayed"])
        #print(value)
        if value > highestnumber:
            highestnumber = int(config["UserLocalConfigStore"]["Software"]["Valve"]["Steam"]["apps"][item]["LastPlayed"])
            GameID = item

    endpoints = {
        "Game" : f"IPlayerService/GetRecentlyPlayedGames/V0001/?steamid={STEAM_USER_ID}&l=json",
        "PlayerAchievements" : f"ISteamUserStats/GetPlayerAchievements/v0001/?appid={GameID}&steamid={STEAM_USER_ID}&l=json"
    }
    RetrievedGameData = requests.get(url=f"https://api.steampowered.com/{endpoints["Game"]}&key={STEAM_API_KEY}")
    GameData = json.loads(RetrievedGameData.content)

    dataReturned = requests.get(url=f"https://api.steampowered.com/{endpoints["PlayerAchievements"]}+&key="+STEAM_API_KEY)
    data = json.loads(dataReturned.content)
    if "achievements" in data["playerstats"].keys():
        achievements = data["playerstats"]["achievements"]
        highesttime = 0
        for item in achievements:
            #print(item)
            if item["achieved"] == 1:
                achievements_completed += 1
            total_achievements += 1
            if item["unlocktime"] >highesttime:
                highesttime = item["unlocktime"]

        for item in achievements:
            if str(item["unlocktime"]) == str(highesttime):
                last_achievement = item["name"]
                #print(last_achievement)
    else:
        last_achievement = "N/A"
        total_achievements = 0
        achievements_completed = 0


    print("New \n\n\n\n\n")
    for item in GameData["response"]["games"]:
        #print(item)
        #print(item["appid"])

        if str(item["appid"]) == str(GameID):
            hash = item["img_icon_url"]
            game_icon = f"https://media.steampowered.com/steamcommunity/public/images/apps/{GameID}/{hash}.jpg"
            game_name = item["name"]
            if int(item["playtime_2weeks"]) <= 120:
                recent_hours = f"{int(item["playtime_2weeks"])} minutes over last two weeks\n{round(float(item["playtime_forever"]/60),2)} hours over lifetime"
            else:
                recent_hours = f"{round(float(item["playtime_2weeks"]/60),2)} hours over last two weeks\n{round(float(item["playtime_forever"]/60),2)} hours over lifetime"


    print(GameID)
    print("\nAttempt to print data\n")
    try:
        print(game_name)
    except:
        print("Error retrieving game name. Likely cause new game in library. Restart of game required.")
        sys.exit()
    print(f"{achievements_completed} / {total_achievements} achievements completed")
    if total_achievements>0:
        completed_percent = round(achievements_completed / total_achievements * 100, 1)
    else:
        completed_percent = -1
    print(recent_hours)
    print(f"Most Recent Achievement: {last_achievement}")
    #print("END OF PROGRAM")

    #VARIABLES FOR PAYLOAD:
    #
    # game_icon (image) DONE
    # game_name DONE
    # recent_hours DONE
    # completed_percent DONE
    # achievements_completed DONE
    # total_achievements DONE
    # last_achievement

    url = f"https://discord.com/api/v9/applications/{DISCORD_APP_ID}/users/{DISCORD_USER_ID}/identities/0/profile"
    if completed_percent >0:
        payload = [
            {"type": 3, "name": "game_icon", "value": {"url": game_icon}},
            {"type": 1, "name": "game_name", "value": str(game_name)},
            {"type": 1, "name": "recent_hours", "value": str(recent_hours)},
            {"type": 1, "name": "completed_percent", "value": str(f"{completed_percent}% Completed")},
            {"type": 2, "name": "achievements_completed", "value": int(achievements_completed)},
            {"type": 2, "name": "total_achievements", "value": int(total_achievements)},
            {"type": 1, "name": "last_achievement", "value": str(f"Latest Achievement: {last_achievement}")}

        ]
    else:
        payload = [
            {"type": 3, "name": "game_icon", "value": {"url": game_icon}},
            {"type": 1, "name": "game_name", "value": str(game_name)},
            {"type": 1, "name": "recent_hours", "value": str(recent_hours)},
            {"type": 1, "name": "completed_percent", "value": str(f"Game has no achievements!")},
            {"type": 2, "name": "achievements_completed", "value": int(achievements_completed)},
            {"type": 2, "name": "total_achievements", "value": int(total_achievements)},
            {"type": 1, "name": "last_achievement", "value": str(f"Latest Achievement: {last_achievement}")}
        ]
    truePayload = {"data": {"dynamic":payload}}

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bot {DISCORD_API_KEY}",
        "User-Agent": "DiscordBot (https://github.com/discord/discord-api-docs, 1.0.0)"
    }
    print(json.dumps(truePayload))
    print(requests.patch(url = url, data = json.dumps(truePayload), headers = headers))
    print("API CALL MADE")
    #Type 1 is for Text.
    #Type 2 is for Numbers.
    #Type 3 is for Images.

while True:
    if(time.time()%120==0):
        print("Tick")
        try:
            UpdateWidget()
        except:
            print("Failed to update widget.")
#UpdateWidget()