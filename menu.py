import os
import subprocess
import sys

def show_menu():
    """Muestra el menú principal"""
    print("\n" + "="*50)
    print("       MENÚ DE REDIRECCIONES")
    print("="*50)
    print("1. Obtener URLs")
    print("2. Generar redirecciones .htaccess")
    print("3. Salir")
    print("="*50)

def get_urls():
    """Ejecuta el script de obtención de URLs"""
    print("\n🔍 Iniciando obtención de URLs...")
    try:
        # Ejecutar el script existente
        result = subprocess.run([sys.executable, "scrape_urls.py"], 
                              capture_output=True, text=True, cwd=".")
        
        if result.returncode == 0:
            print("✅ URLs obtenidas exitosamente!")
            if result.stdout:
                print(result.stdout)
        else:
            print("❌ Error al obtener URLs:")
            if result.stderr:
                print(result.stderr)
    except Exception as e:
        print(f"❌ Error ejecutando el script: {e}")
    
    input("\nPresiona Enter para continuar...")

def generate_redirects():
    """Ejecuta el script de generación de redirecciones"""
    print("\n🔧 Generando archivo .htaccess...")
    try:
        # Ejecutar el script de redirecciones
        result = subprocess.run([sys.executable, "generate_redirects.py"], 
                              capture_output=True, text=True, cwd=".")
        
        if result.returncode == 0:
            print("✅ Archivo .htaccess generado exitosamente!")
            if result.stdout:
                print(result.stdout)
        else:
            print("❌ Error generando redirecciones:")
            if result.stderr:
                print(result.stderr)
    except Exception as e:
        print(f"❌ Error ejecutando el script: {e}")
    
    input("\nPresiona Enter para continuar...")

def main():
    """Función principal del menú"""
    while True:
        show_menu()
        try:
            opcion = input("\nSeleccione una opción (1-3): ").strip()
            
            if opcion == "1":
                get_urls()
            elif opcion == "2":
                generate_redirects()
            elif opcion == "3":
                print("\n👋 ¡Hasta luego!")
                break
            else:
                print("❌ Opción inválida. Por favor seleccione 1, 2 o 3.")
                input("Presiona Enter para continuar...")
                
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            input("Presiona Enter para continuar...")

if __name__ == "__main__":
    main()