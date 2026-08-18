from PIL import Image

def fix_ico():
    input_file = "app_icon.ico"
    output_file = "app_icon_new.ico" # Сохраняем в новый файл, чтобы не сломать старый

    try:
        # Открываем вашу текущую иконку
        img = Image.open(input_file).convert("RGBA")
        print(f"Текущий размер исходной иконки: {img.size}")

        # Подготавливаем все необходимые размеры для Windows (особенно важен 256x256 для трея и проводника)
        sizes = [(16, 16), (32, 32), (48, 48), (256, 256)]

        # Сохраняем как правильный многослойный контейнер
        img.save(output_file, format='ICO', sizes=sizes)
        print(f"\n[УСПЕХ] Создан новый идеальный файл: {output_file}")
        print("Внутри него теперь вложены слои: 16x16, 32x32, 48x48, 256x256.")
        print("\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
        print("ЧТО ДЕЛАТЬ ДАЛЬШЕ:")
        print("1. Закройте программу, если она запущена.")
        print("2. Удалите старый файл 'app_icon.ico'.")
        print("3. Переименуйте 'app_icon_new.ico' в 'app_icon.ico'.")
        print("4. Запустите 'build.bat' заново.")
        print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")

    except FileNotFoundError:
        print(f"[ОШИБКА] Файл '{input_file}' не найден в этой папке!")
        print("Убедитесь, что файл 'app_icon.ico' лежит в той же папке, что и этот скрипт.")
    except Exception as e:
        print(f"[ОШИБКА] Не удалось обработать файл: {e}")
        print("Ваш текущий файл 'app_icon.ico' скорее всего поврежден или пуст.")
        print("Положите любую красивую картинку (в формате PNG или JPG) в эту папку,")
        print("переименуйте её в 'source.png' и замените 4-ю строку в этом скрипте на:")
        print("input_file = 'source.png'")

if __name__ == "__main__":
    fix_ico()
