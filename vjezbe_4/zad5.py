import asyncio

TIMEOUT = 0.3
MAX_POKUSAJA = 3

trajanja = {1: 0.8, 2: 0.6, 3: 0.1}


async def dohvati_brzinu(pokusaj):
    await asyncio.sleep(trajanja[pokusaj])
    return 54


async def dohvati_s_ponavljanjem():
    odgoda = 0.5
    for pokusaj in range(1, MAX_POKUSAJA + 1):
        print(f"Pokušaj {pokusaj}/{MAX_POKUSAJA}", end="")
        try:
            brzina = await asyncio.wait_for(dohvati_brzinu(pokusaj), timeout=TIMEOUT)
        except asyncio.TimeoutError:
            if pokusaj == MAX_POKUSAJA:
                print("  -> Istek vremena. Kamera nije odgovorila. Odustajemo.")
                return None
            print(f"  -> Istek vremena. Sljedeći pokušaj za {odgoda} s.")
            await asyncio.sleep(odgoda)
            odgoda *= 2
        else:
            print(f"  -> Uspjeh: {brzina} km/h")
            return brzina


async def main():
    print("SLUČAJ 1 - treći pokušaj traje 0,1 s\n------------------------------------")
    trajanja[3] = 0.1
    await dohvati_s_ponavljanjem()

    print("\nSLUČAJ 2 - treći pokušaj traje 0,8 s\n------------------------------------")
    trajanja[3] = 0.8
    await dohvati_s_ponavljanjem()


asyncio.run(main())

# Odgovori na pitanja
#
# Slučaj 1: pokušaji 1 i 2 istječu (čeka se 0,5 s pa 1 s), a treći vraća 54 km/h.
#
# Slučaj 2: sva tri pokušaja istječu. Nakon trećeg isteka klijent odmah javlja
# neuspjeh. Poslao je 3 zahtjeva i 2 puta čekao između pokušaja (0,5 s i 1 s).
