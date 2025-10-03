import requests
import json
import hashlib
import hmac
import base64
from datetime import datetime
import sys
import time
import os
import sqlite3
import csv

# ANSI Color Codes
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    WHITE = '\033[97m'
    BG_BLUE = '\033[44m'
    BG_GREEN = '\033[42m'
    BG_CYAN = '\033[46m'

# Configuration
addr = "https://ap1.rscm.co.id/index.php/"
headers = {
    'x-username': 'UMSI',
    'x-token': 'eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJ1c2VyX25tIjoiVU1TSSIsImtleV9hcGkiOiIwOTFhZTdhMjljNDc5NTg2MGY2OWI0MDc3ZThiNDMyYyJ9.WR8akcjm0VbkkykGoGo2ttOShS9z6Q1Pw7C2MjzlO0Y',
    'Content-Type': 'application/json'
}

DB_FILE = "bpjs_data.db"
CSV_FILE = "data.csv"

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    """Print beautiful CLI banner"""
    clear_screen()
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     {Colors.WHITE}██████╗ ██████╗      ██╗███████╗    ██╗  ██╗{Colors.CYAN}              ║
║     {Colors.WHITE}██╔══██╗██╔══██╗     ██║██╔════╝    ██║ ██╔╝{Colors.CYAN}              ║
║     {Colors.WHITE}██████╔╝██████╔╝     ██║███████╗    █████╔╝{Colors.CYAN}               ║
║     {Colors.WHITE}██╔══██╗██╔═══╝ ██   ██║╚════██║    ██╔═██╗{Colors.CYAN}               ║
║     {Colors.WHITE}██████╔╝██║     ╚█████╔╝███████║    ██║  ██╗{Colors.CYAN}              ║
║     {Colors.WHITE}╚═════╝ ╚═╝      ╚════╝ ╚══════╝    ╚═╝  ╚═╝{Colors.CYAN}              ║
║                                                              ║
║          {Colors.GREEN}🏥 SISTEM INFORMASI KESEHATAN NASIONAL 🏥{Colors.CYAN}          ║
║                                                              ║
║              {Colors.YELLOW}Interactive Command Line Interface{Colors.CYAN}              ║
║                   {Colors.WHITE}v2.0 - RSCM Edition{Colors.CYAN}                      ║
╚══════════════════════════════════════════════════════════════╝
{Colors.ENDC}"""
    print(banner)

def print_menu():
    """Display beautiful main menu"""
    menu = f"""
{Colors.BOLD}{Colors.BLUE}┌─────────────────────── MENU UTAMA ───────────────────────┐{Colors.ENDC}
{Colors.CYAN}│                                                          │
│  {Colors.GREEN}[1]{Colors.WHITE} 🔐 Generate Signature         {Colors.CYAN}                   │
│  {Colors.GREEN}[2]{Colors.WHITE} 👤 Cari Info by NIK            {Colors.CYAN}                  │
│  {Colors.GREEN}[3]{Colors.WHITE} 💳 Cari Info by Kartu BPJS     {Colors.CYAN}                  │
│  {Colors.GREEN}[4]{Colors.WHITE} 📋 History Kunjungan           {Colors.CYAN}                  │
│  {Colors.GREEN}[5]{Colors.WHITE} 🔍 Cari SEP by Number          {Colors.CYAN}                  │
│  {Colors.GREEN}[6]{Colors.WHITE} 👨‍⚕️  Get DPJP                   {Colors.CYAN}                  │
│  {Colors.GREEN}[7]{Colors.WHITE} 📅 Get DPJP Kontrol            {Colors.CYAN}                  │
│  {Colors.YELLOW}[8]{Colors.WHITE} 📞 Cari by No Telepon + Auto Enrich{Colors.CYAN}            │
│  {Colors.YELLOW}[9]{Colors.WHITE} 📊 Lihat Semua Data (Limit)   {Colors.CYAN}                  │
│  {Colors.YELLOW}[10]{Colors.WHITE} 🔄 Reload Database dari CSV  {Colors.CYAN}                  │
│  {Colors.GREEN}[0]{Colors.WHITE} 🚪 Exit                        {Colors.CYAN}                  │
│                                                          │
{Colors.BLUE}└──────────────────────────────────────────────────────────┘{Colors.ENDC}
"""
    print(menu)

def loading_animation(text="Processing"):
    """Show loading animation"""
    animation = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    for i in range(20):
        sys.stdout.write(f"\r{Colors.YELLOW}{animation[i % len(animation)]} {text}...{Colors.ENDC}")
        sys.stdout.flush()
        time.sleep(0.1)
    sys.stdout.write("\r" + " " * 50 + "\r")

def print_section_header(title, icon=""):
    """Print section header"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}║{Colors.ENDC} {icon} {Colors.BOLD}{Colors.WHITE}{title.center(56)}{Colors.CYAN}║{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}\n")

def print_success(message):
    """Print success message"""
    print(f"\n{Colors.GREEN}✓ {message}{Colors.ENDC}\n")

def print_error(message):
    """Print error message"""
    print(f"\n{Colors.RED}✗ Error: {message}{Colors.ENDC}\n")

def print_info(message):
    """Print info message"""
    print(f"{Colors.CYAN}ℹ {message}{Colors.ENDC}")

def print_json_response(data):
    """Print raw JSON response (fallback)"""
    print(f"\n{Colors.BOLD}{Colors.GREEN}╭─── Response Data ────────────────────────────────────────────╮{Colors.ENDC}")
    formatted_json = json.dumps(data, indent=2, ensure_ascii=False)
    for line in formatted_json.split('\n'):
        print(f"{Colors.GREEN}│{Colors.ENDC} {Colors.WHITE}{line}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.GREEN}╰──────────────────────────────────────────────────────────────╯{Colors.ENDC}\n")

def print_bpjs_response(data):
    """Print formatted BPJS response with beautiful structure"""
    try:
        # Check metadata
        metadata = data.get("metaData", {})
        code = metadata.get("code", "N/A")
        
        if code != "200":
            print_error(f"Response Code: {code} - {metadata.get('message', 'Error')}")
            return
        
        response = data.get("response", {})
        peserta = response.get("peserta", {})
        
        if not peserta:
            print_error("Data peserta tidak ditemukan dalam response")
            return
        
        # Header
        print(f"\n{Colors.BOLD}{Colors.GREEN}╔══════════════════════════════════════════════════════════════╗{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.GREEN}║{Colors.ENDC}              {Colors.WHITE}DATA PESERTA BPJS KESEHATAN{Colors.GREEN}                 ║{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.GREEN}╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}\n")
        
        # Identitas Peserta
        print(f"{Colors.BOLD}{Colors.CYAN}👤 IDENTITAS PESERTA{Colors.ENDC}")
        print(f"{Colors.CYAN}{'─'*60}{Colors.ENDC}")
        print(f"{Colors.YELLOW}Nama             :{Colors.ENDC} {Colors.WHITE}{peserta.get('nama', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}NIK              :{Colors.ENDC} {Colors.WHITE}{peserta.get('nik', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}No Kartu BPJS    :{Colors.ENDC} {Colors.WHITE}{peserta.get('noKartu', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}Tanggal Lahir    :{Colors.ENDC} {Colors.WHITE}{peserta.get('tglLahir', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}Jenis Kelamin    :{Colors.ENDC} {Colors.WHITE}{'Laki-laki' if peserta.get('sex') == 'L' else 'Perempuan'}{Colors.ENDC}")
        
        umur = peserta.get('umur', {})
        if umur:
            print(f"{Colors.YELLOW}Umur             :{Colors.ENDC} {Colors.WHITE}{umur.get('umurSekarang', 'N/A')}{Colors.ENDC}")
        
        print()
        
        # Status Kepesertaan
        print(f"{Colors.BOLD}{Colors.CYAN}📋 STATUS KEPESERTAAN{Colors.ENDC}")
        print(f"{Colors.CYAN}{'─'*60}{Colors.ENDC}")
        
        status = peserta.get('statusPeserta', {})
        status_text = status.get('keterangan', 'N/A')
        status_color = Colors.GREEN if status.get('kode') == '0' else Colors.RED
        print(f"{Colors.YELLOW}Status           :{Colors.ENDC} {status_color}{status_text}{Colors.ENDC}")
        
        jenis = peserta.get('jenisPeserta', {})
        print(f"{Colors.YELLOW}Jenis Peserta    :{Colors.ENDC} {Colors.WHITE}{jenis.get('keterangan', 'N/A')}{Colors.ENDC}")
        
        hak = peserta.get('hakKelas', {})
        print(f"{Colors.YELLOW}Hak Kelas        :{Colors.ENDC} {Colors.WHITE}{hak.get('keterangan', 'N/A')}{Colors.ENDC}")
        
        print(f"{Colors.YELLOW}TMT              :{Colors.ENDC} {Colors.WHITE}{peserta.get('tglTMT', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}TAT              :{Colors.ENDC} {Colors.WHITE}{peserta.get('tglTAT', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}Cetak Kartu      :{Colors.ENDC} {Colors.WHITE}{peserta.get('tglCetakKartu', 'N/A')}{Colors.ENDC}")
        
        print()
        
        # Fasilitas Kesehatan
        print(f"{Colors.BOLD}{Colors.CYAN}🏥 FASILITAS KESEHATAN{Colors.ENDC}")
        print(f"{Colors.CYAN}{'─'*60}{Colors.ENDC}")
        
        prov = peserta.get('provUmum', {})
        print(f"{Colors.YELLOW}Kode Provider    :{Colors.ENDC} {Colors.WHITE}{prov.get('kdProvider', 'N/A')}{Colors.ENDC}")
        print(f"{Colors.YELLOW}Nama Provider    :{Colors.ENDC} {Colors.WHITE}{prov.get('nmProvider', 'N/A')}{Colors.ENDC}")
        
        print()
        
        # Medical Record
        mr = peserta.get('mr', {})
        if mr and (mr.get('noMR') or mr.get('noTelepon')):
            print(f"{Colors.BOLD}{Colors.CYAN}📞 KONTAK & MEDICAL RECORD{Colors.ENDC}")
            print(f"{Colors.CYAN}{'─'*60}{Colors.ENDC}")
            if mr.get('noMR'):
                print(f"{Colors.YELLOW}No MR            :{Colors.ENDC} {Colors.WHITE}{mr.get('noMR')}{Colors.ENDC}")
            if mr.get('noTelepon'):
                print(f"{Colors.YELLOW}No Telepon       :{Colors.ENDC} {Colors.WHITE}{mr.get('noTelepon')}{Colors.ENDC}")
            print()
        
        # Informasi Tambahan
        info = peserta.get('informasi', {})
        cob = peserta.get('cob', {})
        
        has_additional_info = any([
            info.get('dinsos'),
            info.get('prolanisPRB'),
            info.get('noSKTM'),
            cob.get('nmAsuransi')
        ])
        
        if has_additional_info:
            print(f"{Colors.BOLD}{Colors.CYAN}ℹ️  INFORMASI TAMBAHAN{Colors.ENDC}")
            print(f"{Colors.CYAN}{'─'*60}{Colors.ENDC}")
            
            if info.get('dinsos'):
                print(f"{Colors.YELLOW}Dinsos           :{Colors.ENDC} {Colors.WHITE}{info.get('dinsos')}{Colors.ENDC}")
            if info.get('prolanisPRB'):
                print(f"{Colors.YELLOW}Prolanis PRB     :{Colors.ENDC} {Colors.WHITE}{info.get('prolanisPRB')}{Colors.ENDC}")
            if info.get('noSKTM'):
                print(f"{Colors.YELLOW}No SKTM          :{Colors.ENDC} {Colors.WHITE}{info.get('noSKTM')}{Colors.ENDC}")
            
            if cob.get('nmAsuransi'):
                print(f"{Colors.YELLOW}Asuransi Lain    :{Colors.ENDC} {Colors.WHITE}{cob.get('nmAsuransi')}{Colors.ENDC}")
                print(f"{Colors.YELLOW}No Asuransi      :{Colors.ENDC} {Colors.WHITE}{cob.get('noAsuransi', 'N/A')}{Colors.ENDC}")
            
            print()
        
        # Footer
        print(f"{Colors.GREEN}{'═'*60}{Colors.ENDC}\n")
        
    except Exception as e:
        print_error(f"Gagal memformat response BPJS: {str(e)}")
        # Fallback to raw JSON
        print_json_response(data)

def print_table_row(nik, phone, provider, date):
    """Print table row"""
    print(f"{Colors.CYAN}│{Colors.ENDC} {Colors.WHITE}{nik:<18}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.YELLOW}{phone:<15}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.GREEN}{provider:<15}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BLUE}{date:<20}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC}")

def get_input(prompt, icon="▸"):
    """Get user input with custom styling"""
    return input(f"{Colors.YELLOW}{icon} {prompt}: {Colors.WHITE}").strip()

# ==================== DATABASE FUNCTIONS ====================

def init_database():
    """Initialize SQLite database and load CSV data"""
    if os.path.exists(DB_FILE):
        print_info("Database sudah ada, menggunakan database yang tersedia.")
        # Show database stats
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM patients")
        count = cursor.fetchone()[0]
        conn.close()
        print_success(f"Database berisi {count} records")
        return
    
    if not os.path.exists(CSV_FILE):
        print_error(f"File CSV '{CSV_FILE}' tidak ditemukan!")
        print_info("Pastikan file data.csv ada di direktori yang sama dengan script ini.")
        return
    
    print_section_header("INITIALIZING DATABASE", "🔄")
    print_info("Membuat database SQLite dari file CSV...")
    
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Create table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nik TEXT NOT NULL,
                phone TEXT NOT NULL,
                provider TEXT,
                date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index for faster search
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_phone ON patients(phone)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_nik ON patients(nik)')
        
        # Load CSV data
        with open(CSV_FILE, 'r', encoding='utf-8') as file:
            csv_reader = csv.DictReader(file)
            records = []
            for row in csv_reader:
                records.append((
                    row.get('nik', '').strip(),
                    row.get('phone', '').strip(),
                    row.get('provider', '').strip(),
                    row.get('date', '').strip()
                ))
            
            cursor.executemany(
                'INSERT INTO patients (nik, phone, provider, date) VALUES (?, ?, ?, ?)',
                records
            )
        
        conn.commit()
        count = cursor.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        conn.close()
        
        print_success(f"Database berhasil dibuat! Total {count} records dimuat dari CSV.")
        
    except Exception as e:
        print_error(f"Gagal membuat database: {str(e)}")

def reload_database():
    """Reload database from CSV"""
    print_section_header("RELOAD DATABASE", "🔄")
    
    confirm = get_input("Apakah Anda yakin ingin reload database? Data lama akan dihapus (y/n)")
    
    if confirm.lower() != 'y':
        print_info("Reload dibatalkan.")
        return
    
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
        print_info("Database lama dihapus.")
    
    init_database()

def get_bpjs_info_by_nik_silent(no_nik):
    """Get BPJS info by NIK without user interaction (for auto enrichment)"""
    url = addr + "no_nik"
    body = json.dumps({"no_nik": no_nik})
    
    try:
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        return response.json()
    except Exception as e:
        return {"error": str(e), "message": "Gagal mengambil data dari BPJS"}

def search_by_phone(phone_number):
    """Search patient data by phone number with auto BPJS enrichment"""
    print_section_header("CARI BY NO TELEPON + AUTO ENRICHMENT", "📞")
    
    if not os.path.exists(DB_FILE):
        print_error("Database tidak ditemukan! Pastikan CSV sudah di-load.")
        return
    
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Search with partial match
        cursor.execute('''
            SELECT nik, phone, provider, date 
            FROM patients 
            WHERE phone LIKE ?
        ''', (f'%{phone_number}%',))
        
        results = cursor.fetchall()
        conn.close()
        
        if not results:
            print_error(f"Tidak ada data ditemukan untuk nomor telepon: {phone_number}")
            return
        
        print_success(f"Ditemukan {len(results)} data dari database lokal:")
        
        # Print table header
        print(f"\n{Colors.BOLD}{Colors.CYAN}╭──────────────────────────────────────────────────────────────────────────────────────────╮{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'NIK':<18}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'PHONE':<15}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'PROVIDER':<15}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'DATE':<20}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC}")
        print(f"{Colors.CYAN}├──────────────────────────────────────────────────────────────────────────────────────────┤{Colors.ENDC}")
        
        # Print table rows
        for row in results:
            print_table_row(row[0], row[1], row[2], row[3])
        
        print(f"{Colors.BOLD}{Colors.CYAN}╰──────────────────────────────────────────────────────────────────────────────────────────╯{Colors.ENDC}\n")
        
        # Auto enrichment from BPJS
        print(f"\n{Colors.YELLOW}{'='*70}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.GREEN}🔄 AUTO ENRICHMENT: Mengambil data lengkap dari BPJS...{Colors.ENDC}")
        print(f"{Colors.YELLOW}{'='*70}{Colors.ENDC}\n")
        
        for idx, row in enumerate(results, 1):
            nik = row[0]
            print(f"{Colors.CYAN}📋 Data #{idx} - NIK: {Colors.WHITE}{nik}{Colors.ENDC}")
            
            loading_animation(f"Mengambil data BPJS untuk NIK {nik}")
            bpjs_data = get_bpjs_info_by_nik_silent(nik)
            
            if "error" in bpjs_data:
                print_error(f"Gagal mengambil data: {bpjs_data.get('message', bpjs_data['error'])}")
            else:
                print_success("Data BPJS berhasil diambil!")
                print_bpjs_response(bpjs_data)
            
            # Add separator between results
            if idx < len(results):
                print(f"\n{Colors.CYAN}{'─'*70}{Colors.ENDC}\n")
        
        print(f"\n{Colors.GREEN}✓ Selesai! Total {len(results)} data telah di-enrich dari BPJS.{Colors.ENDC}\n")
        
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def view_all_data(limit=10):
    """View all data with limit"""
    print_section_header("LIHAT SEMUA DATA", "📊")
    
    if not os.path.exists(DB_FILE):
        print_error("Database tidak ditemukan! Pastikan CSV sudah di-load.")
        return
    
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Get total count
        cursor.execute("SELECT COUNT(*) FROM patients")
        total = cursor.fetchone()[0]
        
        # Get limited data
        cursor.execute('''
            SELECT nik, phone, provider, date 
            FROM patients 
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        print_info(f"Menampilkan {len(results)} dari {total} total data\n")
        
        # Print table header
        print(f"{Colors.BOLD}{Colors.CYAN}╭──────────────────────────────────────────────────────────────────────────────────────────╮{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'NIK':<18}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'PHONE':<15}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'PROVIDER':<15}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC} {Colors.BOLD}{'DATE':<20}{Colors.ENDC} {Colors.CYAN}│{Colors.ENDC}")
        print(f"{Colors.CYAN}├──────────────────────────────────────────────────────────────────────────────────────────┤{Colors.ENDC}")
        
        # Print table rows
        for row in results:
            print_table_row(row[0], row[1], row[2], row[3])
        
        print(f"{Colors.BOLD}{Colors.CYAN}╰──────────────────────────────────────────────────────────────────────────────────────────╯{Colors.ENDC}\n")
        
        if total > limit:
            print_info(f"Masih ada {total - limit} data lagi yang tidak ditampilkan.")
        
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

# ==================== BPJS API FUNCTIONS ====================

def generate_signature():
    """Generate BPJS signature"""
    print_section_header("GENERATE SIGNATURE", "🔐")
    
    conspwd = bytes("rs123cm", 'UTF-8')
    consId = bytes("1001", 'UTF-8')
    
    current_dateTime = datetime.now()
    time_stamp = current_dateTime.timestamp()
    timestamp = str(int(time_stamp))
    
    signature = hmac.new(conspwd, msg=consId, digestmod=hashlib.sha256)
    signature1 = signature.digest()
    signature2 = base64.urlsafe_b64encode(signature1)
    
    no_nik = get_input("Enter NIK (tekan Enter untuk default)")
    if not no_nik:
        no_nik = "3271022411930002"
        print_info(f"Menggunakan NIK default: {no_nik}")
    
    body = json.dumps({"no_nik": no_nik})
    
    head = {
        "user_key": "7667cde7074611160336da515d9af9f7",
        "X-cons-id": consId.decode('UTF-8'),
        "X-timestamp": timestamp,
        "X-signature": signature2.decode('UTF-8'),
        "Content-Type": "application/json"
    }
    
    url = "https://new-apijkn.bpjs-kesehatan.go.id/vclaim-rest/no_nik"
    
    try:
        loading_animation("Menghubungi server BPJS")
        response = requests.request("GET", url, headers=head, data=body, timeout=30)
        print_success("Data berhasil diambil!")
        print_bpjs_response(response.json())
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def get_info_by_nik():
    """Get kepesertaan BPJS by NIK"""
    print_section_header("CARI INFO BY NIK", "👤")
    
    no_nik = get_input("Masukkan NIK")
    
    if not no_nik:
        print_error("NIK tidak boleh kosong!")
        return
    
    url = addr + "no_nik"
    body = json.dumps({"no_nik": no_nik})
    
    try:
        loading_animation("Mencari data peserta")
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        print_success("Data peserta ditemukan!")
        print_bpjs_response(response.json())
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def get_info_by_kartu():
    """Get kepesertaan BPJS by no kartu"""
    print_section_header("CARI INFO BY KARTU BPJS", "💳")
    
    no_kartu = get_input("Masukkan No Kartu BPJS")
    
    if not no_kartu:
        print_error("No Kartu tidak boleh kosong!")
        return
    
    url = addr + "no_kartu"
    body = json.dumps({"no_kartu": no_kartu})
    
    try:
        loading_animation("Mencari data kartu")
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        print_success("Data kartu ditemukan!")
        print_bpjs_response(response.json())
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def get_history_kunjungan():
    """Get history kunjungan pelayanan"""
    print_section_header("HISTORY KUNJUNGAN PELAYANAN", "📋")
    
    tgl_sep = get_input("Masukkan Tanggal SEP (YYYY-MM-DD)")
    filter_val = get_input("Masukkan Filter")
    
    if not tgl_sep or not filter_val:
        print_error("Semua field harus diisi!")
        return
    
    url = addr + "history_kunjungan"
    body = json.dumps({
        "tgl_sep": tgl_sep,
        "filter": filter_val
    })
    
    try:
        loading_animation("Mengambil history kunjungan")
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        print_success("History kunjungan berhasil diambil!")
        print_json_response(response.json())
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def search_sep():
    """Search SEP by number"""
    print_section_header("CARI SEP BY NUMBER", "🔍")
    
    no_sep = get_input("Masukkan No SEP")
    
    if not no_sep:
        print_error("No SEP tidak boleh kosong!")
        return
    
    url = addr + "carisep"
    body = json.dumps({"no_sep": no_sep})
    
    try:
        loading_animation("Mencari data SEP")
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        print_success("Data SEP ditemukan!")
        print_json_response(response.json())
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def get_dpjp():
    """Get DPJP"""
    print_section_header("GET DPJP", "👨‍⚕️")
    
    try:
        jenis = int(get_input("Masukkan Jenis (angka)"))
        kode = get_input("Masukkan Kode")
        
        if not kode:
            print_error("Kode tidak boleh kosong!")
            return
        
        url = addr + "dpjp"
        body = json.dumps({
            "jenis": jenis,
            "kode": kode
        })
        
        loading_animation("Mengambil data DPJP")
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        print_success("Data DPJP berhasil diambil!")
        print_json_response(response.json())
    except ValueError:
        print_error("Input tidak valid! Jenis harus berupa angka.")
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def get_dpjp_kontrol():
    """Get DPJP kontrol"""
    print_section_header("GET DPJP KONTROL", "📅")
    
    try:
        jns_kontrol = int(get_input("Masukkan Jenis Kontrol (angka)"))
        poli = get_input("Masukkan Poli")
        tgl = get_input("Masukkan Tanggal (YYYY-MM-DD)")
        
        if not poli or not tgl:
            print_error("Semua field harus diisi!")
            return
        
        url = addr + "dpjpkontrol"
        body = json.dumps({
            "jns_kontrol": jns_kontrol,
            "poli": poli,
            "tgl": tgl
        })
        
        loading_animation("Mengambil data DPJP Kontrol")
        response = requests.request("GET", url, headers=headers, data=body, timeout=30)
        print_success("Data DPJP Kontrol berhasil diambil!")
        print_json_response(response.json())
    except ValueError:
        print_error("Input tidak valid! Jenis Kontrol harus berupa angka.")
    except requests.Timeout:
        print_error("Koneksi timeout! Server tidak merespon.")
    except Exception as e:
        print_error(f"Terjadi kesalahan: {str(e)}")

def search_phone_menu():
    """Menu for phone search"""
    phone = get_input("Masukkan No Telepon (bisa sebagian)")
    if phone:
        search_by_phone(phone)
    else:
        print_error("No telepon tidak boleh kosong!")

def view_data_menu():
    """Menu for viewing data"""
    limit = get_input("Masukkan jumlah data yang ingin ditampilkan (default: 10)")
    try:
        limit = int(limit) if limit else 10
        view_all_data(limit)
    except ValueError:
        print_error("Input harus berupa angka!")

def main():
    """Main CLI loop"""
    print_banner()
    
    # Initialize database on first run
    init_database()
    
    while True:
        print_menu()
        choice = get_input(f"{Colors.BOLD}Pilih menu", "➤")
        
        if choice == "1":
            generate_signature()
        elif choice == "2":
            get_info_by_nik()
        elif choice == "3":
            get_info_by_kartu()
        elif choice == "4":
            get_history_kunjungan()
        elif choice == "5":
            search_sep()
        elif choice == "6":
            get_dpjp()
        elif choice == "7":
            get_dpjp_kontrol()
        elif choice == "8":
            search_phone_menu()
        elif choice == "9":
            view_data_menu()
        elif choice == "10":
            reload_database()
        elif choice == "0":
            print(f"\n{Colors.GREEN}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗{Colors.ENDC}")
            print(f"{Colors.GREEN}{Colors.BOLD}║          Terima kasih telah menggunakan BPJS CLI!        ║{Colors.ENDC}")
            print(f"{Colors.GREEN}{Colors.BOLD}║                    Sampai jumpa! 👋                      ║{Colors.ENDC}")
            print(f"{Colors.GREEN}{Colors.BOLD}╚══════════════════════════════════════════════════════════════╝{Colors.ENDC}\n")
            sys.exit(0)
        else:
            print_error("Pilihan tidak valid! Silakan pilih 0-10.")
        
        input(f"\n{Colors.CYAN}Tekan Enter untuk melanjutkan...{Colors.ENDC}")
        print_banner()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Program dihentikan oleh user. Goodbye! 👋{Colors.ENDC}\n")
        sys.exit(0)
