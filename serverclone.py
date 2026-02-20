import discord
from colorama import Fore, init, Style


def print_add(message):
    print(f'{Fore.GREEN}[+]{Style.RESET_ALL} {message}')

def print_delete(message):
    print(f'{Fore.BLUE}[-]{Style.RESET_ALL} {message}')

def print_warning(message):
    print(f'{Fore.YELLOW}[WARNING]{Style.RESET_ALL} {message}')

def print_error(message):
    print(f'{Fore.RED}[ERROR]{Style.RESET_ALL} {message}')


class Clone:
    @staticmethod
    async def roles_delete(guild_to: discord.Guild):
        for role in guild_to.roles:
            try:
                if role.name != "@everyone":
                    await role.delete()
                    print_delete(f"Удалена роль: {role.name}")
            except discord.Forbidden:
                print_error(f"Ошибка удаления роли: {role.name}")
            except discord.HTTPException:
                print_error(f"Не удается удалить роль: {role.name}")

    @staticmethod
    async def roles_create(guild_to: discord.Guild, guild_from: discord.Guild):
        roles = [r for r in guild_from.roles if r.name != "@everyone"]
        for role in reversed(roles):
            try:
                await guild_to.create_role(
                    name=role.name,
                    permissions=role.permissions,
                    colour=role.colour,
                    hoist=role.hoist,
                    mentionable=role.mentionable
                )
                print_add(f"Создана роль: {role.name}")
            except discord.Forbidden:
                print_error(f"Ошибка создания роли: {role.name}")
            except discord.HTTPException:
                print_error(f"Невозможно создать роль: {role.name}")

    @staticmethod
    async def channels_delete(guild_to: discord.Guild):
        for channel in guild_to.channels:
            try:
                await channel.delete()
                print_delete(f"Удален канал: {channel.name}")
            except discord.Forbidden:
                print_error(f"Ошибка удаления канала: {channel.name}")
            except discord.HTTPException:
                print_error(f"Невозможно удалить канал: {channel.name}")

    @staticmethod
    async def categories_create(guild_to: discord.Guild, guild_from: discord.Guild):
        for category in guild_from.categories:
            try:
                overwrites_to = {}
                for target, overwrite in category.overwrites.items():
                    role = discord.utils.get(guild_to.roles, name=target.name)
                    if role:
                        overwrites_to[role] = overwrite

                new_category = await guild_to.create_category(
                    name=category.name,
                    overwrites=overwrites_to
                )
                await new_category.edit(position=category.position)
                print_add(f"Создана категория: {category.name}")
            except discord.Forbidden:
                print_error(f"Нет прав на создание категории: {category.name}")
            except discord.HTTPException as e:
                print_error(f"Ошибка HTTP при создании категории {category.name}: {e}")
            except Exception as e:
                print_error(f"Неизвестная ошибка при создании категории {category.name}: {e}")

    @staticmethod
    async def create_text_channel(guild_to: discord.Guild, channel_text: discord.TextChannel, category: discord.CategoryChannel = None):
        overwrites_to = {}
        for key, value in channel_text.overwrites.items():
            role = discord.utils.get(guild_to.roles, name=key.name)
            if role:
                overwrites_to[role] = value
        
        try:
            new_channel = await guild_to.create_text_channel(
                name=channel_text.name,
                overwrites=overwrites_to,
                position=channel_text.position,
                topic=channel_text.topic,
                slowmode_delay=channel_text.slowmode_delay,
                nsfw=channel_text.nsfw,
                category=category
            )
            print_add(f"Создан текстовый канал: {channel_text.name}")
            return new_channel
        except Exception as e:
            print_error(f"Ошибка создания текстового канала {channel_text.name}: {e}")
            return None

    @staticmethod
    async def create_voice_channel(guild_to: discord.Guild, channel_voice: discord.VoiceChannel, category: discord.CategoryChannel = None):
        overwrites_to = {}
        for key, value in channel_voice.overwrites.items():
            role = discord.utils.get(guild_to.roles, name=key.name)
            if role:
                overwrites_to[role] = value
        
        try:
            new_channel = await guild_to.create_voice_channel(
                name=channel_voice.name,
                overwrites=overwrites_to,
                position=channel_voice.position,
                bitrate=channel_voice.bitrate,
                user_limit=channel_voice.user_limit,
                category=category
            )
            print_add(f"Создан голосовой канал: {channel_voice.name}")
            return new_channel
        except Exception as e:
            print_error(f"Ошибка создания голосового канала {channel_voice.name}: {e}")
            return None

    @staticmethod
    async def channels_create(guild_to: discord.Guild, guild_from: discord.Guild):
        # Группируем каналы по категориям
        channels_by_category = {}
        no_category_channels = []
        
        for channel in guild_from.channels:
            if isinstance(channel, (discord.TextChannel, discord.VoiceChannel)):
                if channel.category:
                    if channel.category.id not in channels_by_category:
                        channels_by_category[channel.category.id] = []
                    channels_by_category[channel.category.id].append(channel)
                else:
                    no_category_channels.append(channel)
        
        # Создаем каналы без категории
        for channel in no_category_channels:
            if isinstance(channel, discord.TextChannel):
                await Clone.create_text_channel(guild_to, channel)
            elif isinstance(channel, discord.VoiceChannel):
                await Clone.create_voice_channel(guild_to, channel)
        
        # Создаем каналы в категориях с учетом ограничения в 50 каналов
        for category_id, channels in channels_by_category.items():
            # Находим соответствующую категорию в целевом сервере
            source_category = guild_from.get_channel(category_id)
            target_category = None
            for cat in guild_to.categories:
                if cat.name == source_category.name:
                    target_category = cat
                    break
            
            # Разбиваем каналы на группы по 50
            for i in range(0, len(channels), 50):
                batch = channels[i:i+50]
                
                # Создаем каналы в текущей категории
                for channel in batch:
                    if isinstance(channel, discord.TextChannel):
                        await Clone.create_text_channel(guild_to, channel, target_category)
                    elif isinstance(channel, discord.VoiceChannel):
                        await Clone.create_voice_channel(guild_to, channel, target_category)

    @staticmethod
    async def emojis_delete(guild_to: discord.Guild):
        for emoji in guild_to.emojis:
            try:
                await emoji.delete()
                print_delete(f"Удален эмодзи: {emoji.name}")
            except discord.Forbidden:
                print_error(f"Ошибка удаления эмодзи: {emoji.name}")
            except discord.HTTPException:
                print_error(f"Невозможно удалить эмодзи: {emoji.name}")

    @staticmethod
    async def emojis_create(guild_to: discord.Guild, guild_from: discord.Guild):
        for emoji in guild_from.emojis:
            try:
                emoji_image = await emoji.url.read()
                await guild_to.create_custom_emoji(name=emoji.name, image=emoji_image)
                print_add(f"Создан эмодзи: {emoji.name}")
            except discord.Forbidden:
                print_error(f"Невозможно создать эмодзи: {emoji.name}")
            except discord.HTTPException:
                print_error(f"Невозможно создать эмодзи: {emoji.name}")

    @staticmethod
    async def guild_edit(guild_to: discord.Guild, guild_from: discord.Guild):
        try:
            try:
                icon_image = await guild_from.icon_url.read()
            except discord.errors.DiscordException:
                print_warning(f"Нет значка у сервера: {guild_from.name}")
                icon_image = None

            await guild_to.edit(name=guild_from.name)
            if icon_image is not None:
                try:
                    await guild_to.edit(icon=icon_image)
                    print_add(f"Изменен значок сервера: {guild_to.name}")
                except:
                    print_error(f"Ошибка изменения значка сервера: {guild_to.name}")
        except discord.Forbidden:
            print_error(f"Ошибка изменения параметров сервера: {guild_to.name}")