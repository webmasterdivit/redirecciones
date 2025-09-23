import csv
import os
import requests
import time
from urllib.parse import urlparse

def load_existing_htaccess_urls(htaccess_path):
    """Carga las URLs que ya están en el archivo .htaccess existente"""
    existing_urls = set()
    
    if os.path.exists(htaccess_path):
        try:
            with open(htaccess_path, 'r', encoding='utf-8') as file:
                for line in file:
                    line = line.strip()
                    # Buscar líneas de RewriteRule
                    if line.startswith('RewriteRule'):
                        # Extraer la URL de destino de la regla
                        parts = line.split()
                        if len(parts) >= 3:
                            destination = parts[2]
                            # Remover flags como [R=302,L]
                            if destination.endswith('?'):
                                destination = destination[:-1]
                            existing_urls.add(destination)
            
            print(f"📋 Se encontraron {len(existing_urls)} URLs en el .htaccess existente")
        except Exception as e:
            print(f"⚠️  Error leyendo .htaccess existente: {e}")
    else:
        print("📄 No se encontró .htaccess existente, se verificarán todas las URLs")
    
    return existing_urls

def parse_csv_redirects(csv_file):
    """Lee el archivo CSV y extrae las URLs de origen y destino"""
    redirects = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Verificar que las columnas necesarias existan
            if 'url_origen' not in reader.fieldnames or 'url_destino' not in reader.fieldnames:
                print("❌ Error: El CSV debe tener las columnas 'url_origen' y 'url_destino'")
                return []
            
            print("🔍 Procesando redirecciones...\n")
            
            for row_num, row in enumerate(reader, start=2):
                url_origen = row['url_origen'].strip()
                url_destino = row['url_destino'].strip()
                
                if url_origen and url_destino:
                    url_destino_original = url_destino
                    
                    # Eliminar /nuevositio/ de la URL de destino
                    if '/nuevositio/' in url_destino:
                        url_destino = url_destino.replace('/nuevositio/', '/')
                        print(f"📝 Fila {row_num-1}: Removido /nuevositio/ de URL de destino")
                    
                    
                    # Modificar URL de destino si termina en /wines-es/ o /wines/
                    if url_destino.endswith('/wines-es/') or url_destino.endswith('/wines/'):
                    # Eliminar /wines/ y /wines-es/ de las URLs de destino
                        url_destino = url_destino.replace('/wines/', '/')
                        print(f"📝 Fila {row_num-1}: Removido /wines/ de URL de destino")
                        url_destino = url_destino.replace('/wines-es/', '/')
                        print(f"📝 Fila {row_num-1}: Removido /wines-es/ de URL de destino")
                        # Extraer el path del archivo .php de la URL de origen sin la extensión
                        parsed_origen = urlparse(url_origen)
                        path_origen = parsed_origen.path
                        
                        if path_origen.endswith('.php'):
                            # Remover la extensión .php
                            path_sin_extension = path_origen[:-4]
                            url_destino = url_destino + path_sin_extension.lstrip('/')
                            print(f"📝 Fila {row_num-1}: URL modificada automáticamente (agregado path sin .php)")
                        else:
                            print(f"📝 Fila {row_num-1}: Sin modificación automática (no es .php)")
                    else:
                        print(f"📝 Fila {row_num-1}: Sin modificación automática (no termina en /wines/)")
                    
                    # Asegurar que la URL de destino termine siempre con barra
                    if not url_destino.endswith('/'):
                        url_destino = url_destino + '/'
                        print(f"📝 Fila {row_num-1}: Agregada barra al final de URL de destino")
                    
                    # Mostrar la redirección procesada
                    print(f"   🔹 Origen:  {url_origen}")
                    print(f"   🔸 Destino: {url_destino}")
                    if url_destino != url_destino_original:
                        print(f"   📋 Original: {url_destino_original}")
                    print()
                    
                    redirects.append((url_origen, url_destino))
                else:
                    print(f"⚠️  Advertencia: Fila {row_num} tiene URLs vacías, se omite")
                    print()
    
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo {csv_file}")
        return []
    except Exception as e:
        print(f"❌ Error leyendo el CSV: {e}")
        return []
    
    return redirects

def check_url_status(url, timeout=10):
    """Verifica el código de estado HTTP de una URL"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Mobile Safari/537.36'
        }
        response = requests.head(url, headers=headers, timeout=timeout, allow_redirects=True)
        return response.status_code
    except requests.exceptions.RequestException as e:
        print(f"❌ Error verificando {url}: {e}")
        return 0  # Código especial para errores de conexión

def verify_destination_urls(redirects, existing_htaccess_urls):
    """Verifica el estado de todas las URLs de destino"""
    print("\n🔍 Verificando URLs de destino...\n")
    
    valid_redirects = []
    status_logs = {}
    skipped_count = 0
    
    # Crear directorio de salida si no existe
    os.makedirs('output', exist_ok=True)
    
    total_urls = len(redirects)
    
    for i, (url_origen, url_destino) in enumerate(redirects, 1):
        print(f"🌐 Verificando {i}/{total_urls}: {url_destino}")
        
        # Verificar si la URL ya está en el .htaccess existente
        if url_destino in existing_htaccess_urls:
            print(f"⏭️  Ya existe en .htaccess - OMITIDO")
            skipped_count += 1
            # Agregar directamente a válidas sin verificar
            valid_redirects.append((url_origen, url_destino))
            print()
            continue
        
        # Hacer petición HTTP solo si no está en .htaccess
        status_code = check_url_status(url_destino)
        
        if status_code == 0:
            status_key = "connection_error"
            print(f"❌ Error de conexión")
        elif 200 <= status_code <= 299:
            status_key = "2xx"
            print(f"✅ Estado {status_code} - OK")
        else:
            status_key = f"{status_code // 100}.{status_code % 100}"
            print(f"⚠️  Estado {status_code}")
        
        # Agrupar por código de estado
        if status_key not in status_logs:
            status_logs[status_key] = []
        
        status_logs[status_key].append((url_origen, url_destino, status_code))
        
        # Solo agregar a redirecciones válidas si el estado es 2xx
        if 200 <= status_code <= 299:
            valid_redirects.append((url_origen, url_destino))
        
        print()
        
        # Pausa de 5 segundos entre peticiones (solo si se hizo petición HTTP)
        if i < total_urls:  # No pausar después de la última URL
            next_url_exists = False
            # Verificar si la siguiente URL también existe en .htaccess para evitar pausa innecesaria
            if i < len(redirects):
                next_url = redirects[i][1]  # url_destino de la siguiente redirección
                if next_url not in existing_htaccess_urls:
                    next_url_exists = True
            
            if next_url_exists or i == total_urls:
                print("⏱️  Esperando 5 segundos antes de la siguiente petición...")
                time.sleep(5)
    
    # Escribir logs por código de estado
    print(f"\n📝 Generando logs de estado...")
    
    for status_key, urls in status_logs.items():
        if status_key != "2xx":  # Solo crear logs para estados no exitosos
            log_filename = f"output/{status_key}.log"
            
            with open(log_filename, 'w', encoding='utf-8') as log_file:
                log_file.write(f"# URLs con estado {status_key}\n")
                log_file.write(f"# Total: {len(urls)}\n")
                log_file.write(f"# Formato: url_origen -> url_destino (código_estado)\n\n")
                
                for url_origen, url_destino, code in urls:
                    log_file.write(f"{url_origen} -> {url_destino} ({code})\n")
            
            print(f"📄 Log creado: {log_filename} ({len(urls)} URLs)")
    
    print(f"\n📊 Resumen de verificación:")
    print(f"   ⏭️  URLs omitidas (ya en .htaccess): {skipped_count}")
    print(f"   ✅ URLs válidas (2xx + existentes): {len(valid_redirects)}")
    
    for status_key, urls in status_logs.items():
        if status_key != "2xx":
            status_name = {
                "connection_error": "Errores de conexión",
                "3.01": "Redirecciones permanentes (301)",
                "3.02": "Redirecciones temporales (302)",
                "4.04": "No encontradas (404)",
                "5.00": "Errores de servidor (500)"
            }.get(status_key, f"Estado {status_key}")
            
            print(f"   ⚠️  {status_name}: {len(urls)}")
    
    return valid_redirects

def extract_path_from_url(url):
    """Extrae el path de una URL completa"""
    if not url.startswith(('http://', 'https://')):
        # Si no es una URL completa, asumimos que ya es un path
        return url if url.startswith('/') else f'/{url}'
    
    parsed = urlparse(url)
    path = parsed.path
    
    # Si hay query parameters, los incluimos
    if parsed.query:
        path += f'?{parsed.query}'
    
    return path if path else '/'

def generate_htaccess(redirects, output_file):
    """Genera el archivo .htaccess con las redirecciones 302"""
    
    # Crear directorio de salida si no existe
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    print(f"\n🔧 Generando archivo .htaccess...\n")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as file:
            # Escribir header del archivo .htaccess
            file.write("# Archivo .htaccess generado automáticamente\n")
            file.write("# Redirecciones 302 (temporales) - Solo URLs verificadas con estado 2xx\n\n")
            file.write("RewriteEngine On\n\n")
            
            # Generar redirecciones
            for i, (url_origen, url_destino) in enumerate(redirects, 1):
                path_origen = extract_path_from_url(url_origen)
                
                print(f"⚙️  Generando regla {i}: {path_origen} → {url_destino}")
                
                # Escapar caracteres especiales para regex
                path_origen_escaped = path_origen.replace('?', r'\?').replace('.', r'\.')
                
                # Si el path tiene query parameters, usar una regla más específica
                if '?' in path_origen:
                    file.write(f'RewriteCond %{{QUERY_STRING}} ^{path_origen_escaped.split("?")[1]}$\n')
                    file.write(f'RewriteRule ^{path_origen_escaped.split("?")[0][1:]}$ {url_destino}? [R=302,L]\n\n')
                else:
                    # Redirección simple
                    path_rule = path_origen_escaped[1:] if path_origen_escaped.startswith('/') else path_origen_escaped
                    file.write(f'RewriteRule ^{path_rule}/?$ {url_destino} [R=302,L]\n')
            
            file.write("\n# Fin de redirecciones generadas\n")
        
        print(f"\n✅ Archivo .htaccess generado exitosamente: {output_file}")
        print(f"📊 Total de redirecciones válidas: {len(redirects)}")
        
    except Exception as e:
        print(f"❌ Error generando el archivo .htaccess: {e}")

def main():
    """Función principal"""
    csv_file = input("Ingrese el nombre del archivo CSV (por defecto: redirecciones.csv): ").strip()
    
    if not csv_file:
        csv_file = "redirecciones.csv"
    
    if not os.path.exists(csv_file):
        print(f"❌ El archivo {csv_file} no existe.")
        print("\nEl CSV debe tener el siguiente formato:")
        print("url_origen,url_destino")
        print("https://ejemplo.com/pagina1,https://nuevo-sitio.com/nueva-pagina1")
        print("/path/old-page,https://nuevo-sitio.com/new-page")
        return
    
    print(f"🔍 Procesando archivo: {csv_file}")
    redirects = parse_csv_redirects(csv_file)
    
    if not redirects:
        print("❌ No se encontraron redirecciones válidas en el CSV")
        return
    
    # Cargar URLs existentes del .htaccess
    htaccess_path = "output/.htaccess"
    existing_htaccess_urls = load_existing_htaccess_urls(htaccess_path)
    
    # Verificar URLs de destino
    valid_redirects = verify_destination_urls(redirects, existing_htaccess_urls)
    
    if not valid_redirects:
        print("❌ No se encontraron URLs de destino válidas (estado 2xx)")
        return
    
    output_file = "output/.htaccess"
    generate_htaccess(valid_redirects, output_file)

if __name__ == "__main__":
    main()