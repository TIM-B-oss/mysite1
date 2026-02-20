import discord
import aiohttp
import asyncio
from colorama import Fore, init, Style
import platform
import os

# Инициализация цветов
init(autoreset=True)

# Настройка заголовка консоли
os.system("title EMOJI CLONER")
os.system("cls" if platform.system() == "Windows" else "clear")

# Вывод логотипа
print(f"""{Fore.MAGENTA}
                      ███████╗███╗   ███╗ ██████╗ ███╗   ███╗██╗
                      ██╔════╝████╗ ████║██╔═══██╗████╗ ████║██║
                      █████╗  ██╔████╔██║██║   ██║██╔████╔██║██║
                      ██╔══╝  ██║╚██╔╝██║██║   ██║██║╚██╔╝██║██║
                      ███████╗██║ ╚═╝ ██║╚██████╔╝██║ ╚═╝ ██║██║
                      ╚══════╝╚═╝     ╚═╝ ╚═════╝ ╚═╝     ╚═╝╚═╝
                     
                         (1) НАЗВАНИЕ: Emoji Cloner        
                         (2) ВЕРСИЯ: 1.0                    
                         (3) РАЗРАБОТЧИК: ErrorOne                
                                                           
{Style.RESET_ALL}""")

# Конфигурация
TOKEN = input(f'{Fore.CYAN}(1) > Введите токен: ')
SOURCE_GUILD_ID = input(f"{Fore.CYAN}[?] ID исходного сервера: ")
TARGET_GUILD_ID = input(f"{Fore.CYAN}[?] ID целевого сервера: ")
DELETE_EXISTING = input(f"{Fore.CYAN}[?] Удалить существующие эмодзи перед копированием? (y/n): ").lower() == 'y'

intents = discord.Intents.default()
client = discord.Client(intents=intents)

async def get_emoji_image(emoji, session):
    """Загружает изображение эмодзи с повторами при ошибках"""
    extension = "gif" if emoji.animated else "png"
    url = f"https://cdn.discordapp.com/emojis/{emoji.id}.{extension}?v=1"
    
    for attempt in range(1, 4):
        try:
            async with session.get(url, timeout=30) as resp:
                if resp.status == 200:
                    return await resp.read()
                else:
                    print(f"{Fore.YELLOW}⚠️ Попытка {attempt}/3: Ошибка загрузки {emoji.name} (статус: {resp.status})")
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            print(f"{Fore.YELLOW}⚠️ Попытка {attempt}/3: Сетевая ошибка для {emoji.name} ({type(e).__name__})")
        
        await asyncio.sleep(2)
    
    return None

async def copy_emoji(emoji, session, target_guild):
    """Копирует один эмодзи с обработкой ошибок"""
    try:
        image_data = await get_emoji_image(emoji, session)
        if not image_data:
            print(f"{Fore.RED}❌ Не удалось загрузить: {emoji.name}")
            return False

        await target_guild.create_custom_emoji(
            name=emoji.name, 
            image=image_data,
            reason="Копирование эмодзи"
        )
        return True
    except discord.Forbidden:
        print(f"{Fore.RED}❌ Нет прав для создания эмодзи: {emoji.name}")
    except discord.HTTPException as e:
        print(f"{Fore.RED}❌ Ошибка Discord: {emoji.name} ({e.status})")
    except Exception as e:
        print(f"{Fore.RED}❌ Неизвестная ошибка: {emoji.name} - {type(e).__name__}")
    return False

async def delete_all_emojis(guild):
    """Удаляет все эмодзи на сервере"""
    if not guild.me.guild_permissions.manage_emojis:
        print(f"{Fore.RED}❌ Нет прав на удаление эмодзи")
        return False
    
    count = 0
    for emoji in guild.emojis:
        try:
            await emoji.delete(reason="Очистка перед копированием")
            count += 1
            print(f"{Fore.YELLOW}🗑️ Удален: {emoji.name}")
        except discord.HTTPException:
            print(f"{Fore.RED}❌ Ошибка удаления: {emoji.name}")
    
    print(f"{Fore.GREEN}✅ Удалено эмодзи: {count}")
    return True

def get_emoji_limits(guild):
    """Возвращает лимиты эмодзи для сервера"""
    tier = guild.premium_tier
    tier_limits = {
        0: {"static": 50, "animated": 50},
        1: {"static": 100, "animated": 100},
        2: {"static": 150, "animated": 150},
        3: {"static": 250, "animated": 250}
    }
    return tier_limits.get(tier, tier_limits[0])

@client.event
async def on_ready():
    print(f"\n{Fore.GREEN}✅ Успешный вход как: {client.user}")
    
    try:
        # Получаем сервера
        source_guild = client.get_guild(int(SOURCE_GUILD_ID))
        target_guild = client.get_guild(int(TARGET_GUILD_ID))
        
        if not source_guild:
            print(f"{Fore.RED}❌ Исходный сервер не найден")
            return
        if not target_guild:
            print(f"{Fore.RED}❌ Целевой сервер не найден")
            return
        
        # Проверяем права
        if not target_guild.me.guild_permissions.manage_emojis:
            print(f"{Fore.RED}❌ Нет прав на управление эмодзи на целевом сервере")
            return
        
        # Статистика
        source_emojis = source_guild.emojis
        source_static = sum(1 for e in source_emojis if not e.animated)
        source_animated = sum(1 for e in source_emojis if e.animated)
        
        # Лимиты целевого сервера
        limits = get_emoji_limits(target_guild)
        current_emojis = target_guild.emojis
        current_static = sum(1 for e in current_emojis if not e.animated)
        current_animated = sum(1 for e in current_emojis if e.animated)
        
        # Расчет доступных слотов
        free_static = max(0, limits["static"] - current_static)
        free_animated = max(0, limits["animated"] - current_animated)
        
        # Отчет
        print(f"\n{Fore.CYAN}=== ИСХОДНЫЙ СЕРВЕР ===")
        print(f"{Fore.YELLOW}• Имя: {source_guild.name}")
        print(f"{Fore.YELLOW}• Эмодзи: {len(source_emojis)}")
        print(f"{Fore.YELLOW}• Статические: {source_static}")
        print(f"{Fore.YELLOW}• Анимированные: {source_animated}")
        
        print(f"\n{Fore.CYAN}=== ЦЕЛЕВОЙ СЕРВЕР ===")
        print(f"{Fore.YELLOW}• Имя: {target_guild.name}")
        print(f"{Fore.YELLOW}• Тир: {target_guild.premium_tier}")
        print(f"{Fore.YELLOW}• Лимиты: {limits['static']} стат., {limits['animated']} аним.")
        print(f"{Fore.YELLOW}• Текущие: {len(current_emojis)} (стат.: {current_static}, аним.: {current_animated})")
        print(f"{Fore.YELLOW}• Свободно: {free_static} стат., {free_animated} аним.")
        
        # Удаление существующих эмодзи
        if DELETE_EXISTING and current_emojis:
            print(f"\n{Fore.RED}⚠️ УДАЛЕНИЕ СУЩЕСТВУЮЩИХ ЭМОДЗИ...")
            if await delete_all_emojis(target_guild):
                free_static = limits["static"]
                free_animated = limits["animated"]
            else:
                print(f"{Fore.RED}❌ Пропуск удаления эмодзи")
        
        # Фильтрация эмодзи по доступным слотам
        static_to_copy = []
        animated_to_copy = []
        
        for emoji in source_emojis:
            if emoji.animated and len(animated_to_copy) < free_animated:
                animated_to_copy.append(emoji)
            elif not emoji.animated and len(static_to_copy) < free_static:
                static_to_copy.append(emoji)
        
        total_to_copy = len(static_to_copy) + len(animated_to_copy)
        print(f"\n{Fore.CYAN}=== ПЛАН КОПИРОВАНИЯ ===")
        print(f"{Fore.YELLOW}• Будет скопировано: {total_to_copy}/{len(source_emojis)}")
        print(f"{Fore.YELLOW}• Статических: {len(static_to_copy)}")
        print(f"{Fore.YELLOW}• Анимированных: {len(animated_to_copy)}")
        
        if total_to_copy == 0:
            print(f"{Fore.RED}❌ Нет эмодзи для копирования")
            return
        
        # Подтверждение
        confirm = input(f"\n{Fore.CYAN}[?] Начать копирование? (y/n): ").lower()
        if confirm != 'y':
            print(f"{Fore.RED}❌ Отменено пользователем")
            return
        
        # Копирование эмодзи
        async with aiohttp.ClientSession() as session:
            # Копируем статические эмодзи
            if static_to_copy:
                print(f"\n{Fore.BLUE}🔄 КОПИРОВАНИЕ СТАТИЧЕСКИХ ЭМОДЗИ ({len(static_to_copy)})")
                success_static = 0
                for i, emoji in enumerate(static_to_copy, 1):
                    if await copy_emoji(emoji, session, target_guild):
                        success_static += 1
                    print(f"{Fore.CYAN}⏳ Прогресс: {i}/{len(static_to_copy)}")
                    if i % 5 == 0:  # Пауза после каждых 5
                        await asyncio.sleep(1)
                print(f"{Fore.GREEN}✅ Статических скопировано: {success_static}/{len(static_to_copy)}")
            
            # Копируем анимированные эмодзи с увеличенной паузой
            if animated_to_copy:
                print(f"\n{Fore.MAGENTA}🔄 КОПИРОВАНИЕ АНИМИРОВАННЫХ ЭМОДЗИ ({len(animated_to_copy)})")
                success_animated = 0
                for i, emoji in enumerate(animated_to_copy, 1):
                    if await copy_emoji(emoji, session, target_guild):
                        success_animated += 1
                    print(f"{Fore.CYAN}⏳ Прогресс: {i}/{len(animated_to_copy)}")
                    await asyncio.sleep(3)  # Важная пауза для анимированных
                print(f"{Fore.GREEN}✅ Анимированных скопировано: {success_animated}/{len(animated_to_copy)}")
        
        # Итоговый отчет
        print(f"\n{Fore.GREEN}✅ ОПЕРАЦИЯ ЗАВЕРШЕНА УСПЕШНО!")
        print(f"{Fore.YELLOW}• Всего скопировано: {success_static + success_animated}/{total_to_copy}")
        print(f"{Fore.YELLOW}• Статические: {success_static}/{len(static_to_copy)}")
        print(f"{Fore.YELLOW}• Анимированные: {success_animated}/{len(animated_to_copy)}")
        
    except Exception as e:
        print(f"{Fore.RED}❌ КРИТИЧЕСКАЯ ОШИБКА: {type(e).__name__} - {e}")
    finally:
        await client.close()
        await asyncio.sleep(2)
        input("\nНажмите Enter для выхода...")

# Запуск клиента
try:
    client.run(TOKEN, bot=False)
except discord.LoginFailure:
    print(f"{Fore.RED}❌ Ошибка аутентификации. Проверьте токен")
    input("Нажмите Enter для выхода...")
except Exception as e:
    print(f"{Fore.RED}❌ Ошибка запуска: {type(e).__name__} - {e}")
    input("Нажмите Enter для выхода...")