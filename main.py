from os import system
import platform
import discord
import asyncio
import aiohttp
from colorama import Fore, init, Style
from serverclone import Clone

# Инициализация цветов и заголовка
init(autoreset=True)
mytitle = "MSH CLONER"
system("title " + mytitle)
system("cls" if platform.system() == "Windows" else "clear")

# Вывод логотипа
print(f"""{Fore.LIGHTRED_EX}
                    
          ████████╗███████╗░█████╗░███╗░░░███╗  ░█████╗░██╗░░░░░██████╗░██╗░░██╗░█████╗░
          ╚══██╔══╝██╔════╝██╔══██╗████╗░████║  ██╔══██╗██║░░░░░██╔══██╗██║░░██║██╔══██╗
          ░░░██║░░░█████╗░░███████║██╔████╔██║  ███████║██║░░░░░██████╔╝███████║███████║
          ░░░██║░░░██╔══╝░░██╔══██║██║╚██╔╝██║  ██╔══██║██║░░░░░██╔═══╝░██╔══██║██╔══██║
          ░░░██║░░░███████╗██║░░██║██║░╚═╝░██║  ██║░░██║███████╗██║░░░░░██║░░██║██║░░██║
          ░░░╚═╝░░░╚══════╝╚═╝░░╚═╝╚═╝░░░░░╚═╝  ╚═╝░░╚═╝╚══════╝╚═╝░░░░░╚═╝░░╚═╝╚═╝░░╚═╝

                         ╔═══                                       ═══╗
                         ║(1)НАЗВАНИЕ ПРОГРАММЫ: Мир Шаблоно 2.0       ║
                         ║─────────────                                ║
                         ║(2)ВЕРСИЯ ПРОГРАММЫ: 2.0                     ║    
                         ║─────────────                                ║
                         ║(3)РАЗРАБОТЧИК: kullerboss_msh, error4c      ║
                         ║─────────────                                ║
                         ║(4)DISCORD ССЫЛКА: gg.RfqCzFY7Vz             ║   
                         ╚═══                                       ═══╝        
                                                           
{Style.RESET_ALL}""")

# Ввод токена и ID серверов
token = input(f'{Fore.RED}(1) > Введите токен: ')
input_guild_id = input(f'{Fore.RED}(2) > ID сервера, который хотите клонировать: ')
output_guild_id = input(f'{Fore.RED}(3) > ID сервера, куда клонировать: ')

# Создаем клиент здесь, перед определением событий
intents = discord.Intents.all()
client = discord.Client(intents=intents)

async def copy_emoji(emoji, session, guild_to):
    try:
        extension = "gif" if emoji.animated else "png"
        url = f"https://cdn.discordapp.com/emojis/{emoji.id}.{extension}?v=1"
        
        # Увеличенные таймауты для анимированных эмодзи
        timeout = aiohttp.ClientTimeout(total=90 if emoji.animated else 30)
        
        async with session.get(url, timeout=timeout) as resp:
            if resp.status == 200:
                image = await resp.read()
                
                # Для анимированных эмодзи добавляем дополнительные попытки
                max_attempts = 5 if emoji.animated else 3
                
                for attempt in range(1, max_attempts + 1):
                    try:
                        # Увеличенный таймаут для создания анимированных эмодзи
                        create_timeout = 60.0 if emoji.animated else 30.0
                        await asyncio.wait_for(
                            guild_to.create_custom_emoji(
                                name=emoji.name, 
                                image=image,
                                reason="Клонирование сервера"
                            ),
                            timeout=create_timeout
                        )
                        print(f"{Fore.GREEN}✅ Эмодзи украден: {emoji.name}")
                        return  # Успешное копирование
                    except asyncio.TimeoutError:
                        print(f"{Fore.YELLOW}⚠️ Таймаут кражи (попытка {attempt}/{max_attempts}): {emoji.name}")
                        # Увеличиваем паузу между попытками
                        await asyncio.sleep(3 * attempt)
                    except discord.HTTPException as e:
                        # Если ошибка 429 (слишком много запросов), ждем
                        if e.status == 429:
                            retry_after = e.retry_after or 5
                            print(f"{Fore.YELLOW}⚠️ Rate limit (попытка {attempt}/{max_attempts}): Ждем {retry_after} сек.")
                            await asyncio.sleep(retry_after)
                        else:
                            print(f"{Fore.RED}❌ Discord ошибка: {emoji.name} (код {e.status})")
                            return
                
                print(f"{Fore.RED}❌ Не удалось украсть после {max_attempts} попыток: {emoji.name}")
            else:
                print(f"{Fore.RED}❌ Ошибка загрузки: {emoji.name} (статус: {resp.status})")
    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        print(f"{Fore.RED}❌ Сетевая ошибка: {emoji.name} ({type(e).__name__})")
    except discord.Forbidden:
        print(f"{Fore.RED}❌ Нет прав: {emoji.name}")
    except Exception as e:
        print(f"{Fore.RED}❌ Неизвестная ошибка: {emoji.name} - {type(e).__name__}")

@client.event
async def on_ready():
    print(f'{Fore.YELLOW}Запущен аккаунт: {client.user}')
    print(f'{Fore.YELLOW}Начинаю красть...')

    try:
        guild_from = client.get_guild(int(input_guild_id))
        guild_to = client.get_guild(int(output_guild_id))
        
        if not guild_from:
            print(f"{Fore.RED}❌ Не найден исходный сервер с ID: {input_guild_id}")
            await client.close()
            return
            
        if not guild_to:
            print(f"{Fore.RED}❌ Не найден целевой сервер с ID: {output_guild_id}")
            await client.close()
            return
        
        # Проверка прав бота на целевом сервере
        bot_member = guild_to.get_member(client.user.id)
        if not bot_member:
            print(f"{Fore.RED}❌ Бот не найден на целевом сервере")
            await client.close()
            return
            
        # Проверка прав
        if not bot_member.guild_permissions.manage_emojis:
            print(f"{Fore.RED}❌ У бота нет прав на управление эмодзи")
            await client.close()
            return
        
        # Сбор статистики для отображения
        categories = len(guild_from.categories)
        text_channels = len([c for c in guild_from.channels if isinstance(c, discord.TextChannel)])
        voice_channels = len([c for c in guild_from.channels if isinstance(c, discord.VoiceChannel)])
        roles = len(guild_from.roles) - 1
        
        # Информация об эмодзи
        static_emojis = [e for e in guild_from.emojis if not e.animated]
        animated_emojis = [e for e in guild_from.emojis if e.animated]
        total_emojis = len(guild_from.emojis)
        
        # Проверка доступных слотов
        tier = guild_to.premium_tier
        tier_limits = {
            0: {"static": 50, "animated": 50},  # Сервер без бустов
            1: {"static": 100, "animated": 100},
            2: {"static": 150, "animated": 150},
            3: {"static": 250, "animated": 250}
        }
        limits = tier_limits.get(tier, tier_limits[0])
        
        # Подсчет текущих эмодзи
        current_emojis = guild_to.emojis
        current_static = sum(1 for e in current_emojis if not e.animated)
        current_animated = sum(1 for e in current_emojis if e.animated)
        
        # Расчет свободных слотов
        free_static_slots = max(0, limits["static"] - current_static)
        free_animated_slots = max(0, limits["animated"] - current_animated)
        
        # Отображение информации о клонировании
        print(f"\n{Fore.CYAN}=== ИНФОРМАЦИЯ О КЛОНИРОВАНИИ ===")
        print(f"{Fore.YELLOW}• Исходный сервер: {guild_from.name}")
        print(f"{Fore.YELLOW}• Целевой сервер: {guild_to.name}")
        print(f"{Fore.YELLOW}• Категории: {categories}")
        print(f"{Fore.YELLOW}• Текстовые каналы: {text_channels}")
        print(f"{Fore.YELLOW}• Голосовые каналы: {voice_channels}")
        print(f"{Fore.YELLOW}• Роли: {roles}")
        print(f"{Fore.YELLOW}• Эмодзи: {total_emojis} (стат: {len(static_emojis)}, аним: {len(animated_emojis)})")
        print(f"{Fore.YELLOW}• Тир сервера: {tier}")
        print(f"{Fore.YELLOW}• Лимиты: стат. {limits['static']}, аним. {limits['animated']}")
        print(f"{Fore.YELLOW}• Свободных слотов: стат. {free_static_slots}, аним. {free_animated_slots}")
        
        # Пауза перед началом клонирования
        print(f"\n{Fore.MAGENTA}Клонирование начнется через 5 секунд...")
        await asyncio.sleep(5)

        # Удаление существующего контента
        print(f"{Fore.YELLOW}🗑️ Очистка целевого сервера...")
        await asyncio.gather(
            Clone.roles_delete(guild_to),
            Clone.channels_delete(guild_to)
        )

        # Клонирование основных элементов
        print(f"{Fore.YELLOW}🔄 Клонирование сервера...")
        await asyncio.gather(
            Clone.guild_edit(guild_to, guild_from),
            Clone.roles_create(guild_to, guild_from),
            Clone.categories_create(guild_to, guild_from)
        )

        # Создание каналов с обработкой ограничений
        print(f"{Fore.YELLOW}📁 Создание каналов...")
        await Clone.channels_create(guild_to, guild_from)

        print(f"\n{Fore.YELLOW}📁 Копирование эмодзи...")
        
        # Определение эмодзи для копирования
        static_emojis_to_copy = static_emojis[:free_static_slots]
        animated_emojis_to_copy = animated_emojis[:free_animated_slots]
        
        print(f"{Fore.CYAN}• Статических для копирования: {len(static_emojis_to_copy)}/{len(static_emojis)}")
        print(f"{Fore.CYAN}• Анимированных для копирования: {len(animated_emojis_to_copy)}/{len(animated_emojis)}")
        
        # Копирование статических эмодзи
        if static_emojis_to_copy:
            print(f"{Fore.BLUE}🔄 Копирование статических эмодзи ({len(static_emojis_to_copy)})...")
            async with aiohttp.ClientSession() as session:
                for i, emoji in enumerate(static_emojis_to_copy, 1):
                    await copy_emoji(emoji, session, guild_to)
                    print(f"{Fore.CYAN}⏳ Прогресс: {i}/{len(static_emojis_to_copy)}")
                    if i % 5 == 0:  # Пауза после каждых 5
                        await asyncio.sleep(1)
        
        # Копирование анимированных эмодзи
        if animated_emojis_to_copy:
            print(f"{Fore.MAGENTA}🔄 Копирование анимированных эмодзи ({len(animated_emojis_to_copy)})...")
            async with aiohttp.ClientSession() as session:
                for i, emoji in enumerate(animated_emojis_to_copy, 1):
                    # Создаем задачу для каждого эмодзи
                    task = asyncio.create_task(copy_emoji(emoji, session, guild_to))
                    
                    # Ждем завершения задачи, но без жесткого таймаута
                    try:
                        await asyncio.wait_for(task, timeout=120.0)
                    except asyncio.TimeoutError:
                        print(f"{Fore.RED}⚠️ Общий таймаут обработки: {emoji.name}")
                    
                    print(f"{Fore.CYAN}⏳ Прогресс: {i}/{len(animated_emojis_to_copy)}")
                    
                    # Увеличенная пауза для анимированных
                    await asyncio.sleep(5)  # 5 секунд между эмодзи

        # Завершающее сообщение
        print(f"""{Fore.GREEN}
  __  __    _____   _    _      _____   _         ____    _   _   ______   _____  
 |  \/  |  / ____| | |  | |    / ____| | |       / __ \  | \ | | |  ____| |  __ \ 
 | \  / | | (___   | |__| |   | |      | |      | |  | | |  \| | | |__    | |__) |
 | |\/| |  \___ \  |  __  |   | |      | |      | |  | | | . ` | |  __|   |  _  / 
 | |  | |  ____) | | |  | |   | |____  | |____  | |__| | | |\  | | |____  | | \ \ 
 |_|  |_| |_____/  |_|  |_|    \_____| |______|  \____/  |_| \_| |______| |_|  \_\
{Style.RESET_ALL}""")
        
    except Exception as e:
        print(f"{Fore.RED}❌ Ужасная ошибка: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Задержка перед закрытием
        print(f"{Fore.YELLOW}Завершение работы через 6 секунд...")
        await asyncio.sleep(6)
        await client.close()

try:
    client.run(token, bot=False)
except Exception as e:
    print(f"{Fore.RED}❌ Ошибка запуска: {e}")
    input("Нажмите Enter для выхода...")