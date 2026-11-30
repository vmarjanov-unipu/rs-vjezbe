import asyncio
import sys
from pathlib import Path

import aiohttp

BAZNI_URL = "https://fipubot.unipu.hr/rs3"
ENV = Path(__file__).with_name(".env")

UPUTE = """Upotreba:
  python kamere.py registracija   registrira UNIPU_EMAIL iz .env i u .env sprema lozinku
  python kamere.py token          prijava s podacima iz .env i dohvat JWT tokena
  python kamere.py kamere         popis kamera (oznaka, grad, ulaz)
  """


def ucitaj_env():
    """Vraća (email, lozinka) iz .env datoteke; lozinka može biti prazna."""
    if not ENV.exists():
        raise SystemExit("Greška: nema .env datoteke.\n")
    podaci = dict(linija.split("=", 1) for linija in ENV.read_text().splitlines())
    if not podaci["UNIPU_EMAIL"]:
        raise SystemExit("Greška: u .env nije upisan UNIPU_EMAIL.\n")
    return podaci["UNIPU_EMAIL"], podaci["UNIPU_LOZINKA"]


async def registracija(session, email):
    """POST /auth/register -> lozinka (spremamo ju u .env)."""
    async with session.post(f"{BAZNI_URL}/auth/register", json={"unipu_email": email}) as resp:
        podaci = await resp.json()
        if resp.status != 200:
            raise SystemExit(f"Registracija neuspješna ({resp.status}): {podaci['detail']}")
    ENV.write_text(f"UNIPU_EMAIL={email}\nUNIPU_LOZINKA={podaci['lozinka']}\n")
    print(f"Registriran {email}, lozinka spremljena u .env")


async def prijava(session, email, lozinka):
    """POST /auth/login -> JWT token."""
    async with session.post(
        f"{BAZNI_URL}/auth/login",
        json={"unipu_email": email, "lozinka": lozinka},
    ) as resp:
        podaci = await resp.json()
        if resp.status != 200:
            raise SystemExit(f"Prijava neuspješna ({resp.status}): {podaci['detail']}")
        return podaci["access_token"]


async def popis_kamera(session):
    """GET /kamere -> ispis oznake, grada i ulaza svake kamere."""
    async with session.get(f"{BAZNI_URL}/kamere") as resp:
        kamere = await resp.json()
        if resp.status != 200:
            raise SystemExit(f"Dohvat kamera neuspješan ({resp.status}): {kamere['detail']}")
    for k in kamere:
        print(f"{k['kamera_id']:6} {k['grad']:8} {k['ulaz']}")


async def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("registracija", "token", "kamere"):
        raise SystemExit(UPUTE)

    email, lozinka = ucitaj_env()
    async with aiohttp.ClientSession() as session:
        if sys.argv[1] == "registracija":
            await registracija(session, email)
            return

        if not lozinka:
            raise SystemExit("Greška: u .env nije upisana UNIPU_LOZINKA.\n"
                             "Registrirajte se: python kamere.py registracija")
        token = await prijava(session, email, lozinka)

        if sys.argv[1] == "token":
            print(f"Authorization: Bearer {token}")
        else:
            session.headers["Authorization"] = f"Bearer {token}"
            await popis_kamera(session)


if __name__ == "__main__":
    asyncio.run(main())
