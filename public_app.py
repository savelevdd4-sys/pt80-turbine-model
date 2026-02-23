"""
public_app.py - Запуск приложения с публичным доступом
"""

from pyngrok import ngrok
import subprocess
import threading
import time
import os

# Цвета для красивого вывода
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_banner():
    """Красивый баннер"""
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.GREEN}🚀 ПТ-80 Турбина - Публичный доступ{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"\n{Colors.YELLOW}📢 Отправьте эту ссылку друзьям:{Colors.END}")

def run_streamlit():
    """Запуск Streamlit приложения"""
    os.system("streamlit run app_final.py --server.port 8501 --server.address 0.0.0.0")

def main():
    print_banner()
    
    # Запускаем Streamlit в отдельном потоке
    print(f"{Colors.BLUE}▶ Запуск Streamlit сервера...{Colors.END}")
    thread = threading.Thread(target=run_streamlit)
    thread.daemon = True
    thread.start()
    
    # Ждем запуска
    time.sleep(5)
    
    try:
        # Создаем публичный туннель
        print(f"{Colors.BLUE}▶ Создание публичного туннеля через ngrok...{Colors.END}")
        public_url = ngrok.connect(8501)
        
        print(f"\n{Colors.GREEN}{'='*60}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}✅ ПРИЛОЖЕНИЕ ДОСТУПНО!{Colors.END}")
        print(f"{Colors.GREEN}{'='*60}{Colors.END}")
        print(f"\n{Colors.YELLOW}📱 Отправьте эту ссылку друзьям:{Colors.END}")
        print(f"{Colors.BOLD}{Colors.BLUE}{public_url}{Colors.END}")
        print(f"\n{Colors.RED}⚠️  Важно:{Colors.END}")
        print(f"   • Ссылка работает, пока запущена эта программа")
        print(f"   • Не закрывайте это окно")
        print(f"   • Нажмите Ctrl+C для остановки")
        print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
        
        # Держим программу запущенной
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}⏹ Останавливаем сервер...{Colors.END}")
        ngrok.kill()
        print(f"{Colors.GREEN}✅ Сервер остановлен{Colors.END}")
    except Exception as e:
        print(f"{Colors.RED}❌ Ошибка: {e}{Colors.END}")
        print(f"\n{Colors.YELLOW}💡 Проверьте установку ngrok: pip install pyngrok{Colors.END}")

if __name__ == "__main__":
    main()