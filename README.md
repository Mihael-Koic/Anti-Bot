# Discord bot za brisanje uvreda

## 0. Preduvjeti

Na Ubuntu serveru vam treba Docker i Docker Compose. Instalirajte ih sa ovim naredbama:

```bash
sudo apt update
sudo apt install -y ca-certificates curl gnupg lsb-release

sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
sudo chmod a+r /etc/apt/keyrings/docker.gpg

echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

sudo usermod -aG docker $USER
```

Nakon instalacije se **odjavite i prijavite ponovo** (ili pokrenite `newgrp docker`) da biste mogli pokretati Docker naredbe bez `sudo`.

---

## 1. Napravite bota

1. https://discord.com/developers/applications -> **New Application**
2. **Bot** -> **Reset Token** i kopirajte token (ne dijelite ga ni s kim)
3. **Bot** -> **Privileged Gateway Intents** -> uključite **Message Content Intent**
4. **OAuth2** -> **URL Generator**: scope `bot`; dozvole `View Channels`,
   `Send Messages`, `Send Messages in Threads`, `Read Message History`, `Manage Messages`
5. Otvorite dobiveni link i dodajte bota na server

---

## 2. Preuzmite bot na server

```bash
git clone https://github.com/Mihael-Koic/Anti-Bot.git discord-filter-bot
cd discord-filter-bot
```

Ako već imate datoteke lokalno, kopirajte ih na server:

```bash
scp -r /path/to/discord-filter-bot ubuntu@<IP-SERVERA>:~/discord-filter-bot
```

---

## 3. Pripremite konfiguraciju (obavezno prije pokretanja)

Kopirajte example datoteku:

```bash
cp .env.example .env
```

Urijedite `.env` i upišite svoj Discord token:

```bash
nano .env
```

Sadržaj bi trebao izgledati ovako:

```
DISCORD_TOKEN=TvojBotTokenOvdje
WARN_USER=true
EXEMPT_MODS=false
```

- `DISCORD_TOKEN` — token bota iz Discord Developer Portala
- `WARN_USER` — pošalji li kratko upozorenje autoru poruke (`true`/`false`)
- `EXEMPT_MODS` — `true` ako moderatorima se poruke ne brišu

---

## 4. Izgradite i pokrenite bota kroz Docker

```bash
docker compose up -d --build
```

Provjerite logove:

```bash
docker compose logs -f
```

Trebale bi se pisati nešto kao `Prijavljen kao ...`.

---

## 5. Korisne naredbe za upravljanje

| Naredba | Što radi |
|---------|----------|
| `docker compose up -d --build` | Gradi i pokreće bota u pozadini |
| `docker compose logs -f` | Prati logove u realnom vremenu |
| `docker compose down` | Zaustavlja i briše kontejnere |
| `docker compose restart` | Restartira bota (npr. nakon promjene `words.txt`) |
| `docker compose ps` | Provjeri status kontejnera |

---

## 6. Uređivanje popisa zabranjenih riječi

Urijedite `words.txt`, zatim restartirajte bota:

```bash
nano words.txt
docker compose restart
```

---

## Kratka verzija (sve za jedan put)

```bash
cd ~/discord-filter-bot
cp .env.example .env
nano .env            # upiši DISCORD_TOKEN
docker compose up -d --build
docker compose logs -f
```

Bot sada radi u pozadini i briše poruke koje sadrže riječi iz `words.txt`.

---

## Ograničenja

- Briše samo riječi s popisa; uvrede napisane drugim riječima neće prepoznati.
- Ne čita slike, glasovne poruke, ankete ni nazive korisnika.
- Ne briše poruke poslane prije pokretanja (osim ako ih netko uredi).
- `ne znate` / `ne znaš` brišu i obična pitanja ("Ne znate li koliko je sati?").
