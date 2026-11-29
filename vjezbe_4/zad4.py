import asyncio
import time

BROJ_ZAHTJEVA = 8
TRAJANJE_OBRADE = 1

aktivni = 0
najvise_aktivnih = 0


async def obradi_zahtjev(broj_zahtjeva, semafor):
    global aktivni, najvise_aktivnih
    async with semafor:
        aktivni += 1
        najvise_aktivnih = max(najvise_aktivnih, aktivni)
        print(f"Zahtjev {broj_zahtjeva}: započinje obradu (aktivnih: {aktivni})")
        await asyncio.sleep(TRAJANJE_OBRADE)
        aktivni -= 1
        print(f"Zahtjev {broj_zahtjeva}: završen")
        return broj_zahtjeva


async def main(ogranicenje):
    global aktivni, najvise_aktivnih
    aktivni = 0
    najvise_aktivnih = 0

    semafor = asyncio.Semaphore(ogranicenje)
    start = time.perf_counter()
    await asyncio.gather(
        *[obradi_zahtjev(i, semafor) for i in range(1, BROJ_ZAHTJEVA + 1)]
    )
    trajanje = time.perf_counter() - start

    print(f"\nOgraničenje: {ogranicenje}")
    print(f"Najveći broj aktivnih zahtjeva: {najvise_aktivnih}")
    print(f"Ukupno trajanje: {trajanje:.2f} s\n")


for ogranicenje in (3, 4):
    asyncio.run(main(ogranicenje))

# Odgovori na pitanja:
#
# Procjena ukupnog trajanja bi bila ceil(broj_zahtjeva / ograničenje) * trajanje_jedne_obrade
#
# Dakle, za ograničenje 3 bi bilo ceil(8 / 3) = 3 skupine -> cca 3 sekunde (3 + 3 + 2 zahtjeva),
# dok bi za ograničenje 4 bilo ceil(8 / 4) = 2 skupine -> cca 2 sekunde (4 + 4 zahtjeva)
#
# Najveći zabilježeni broj aktivnih zahtjeva jednak je ograničenju (3, odnosno 4).
