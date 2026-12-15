# Reflektion

Här går jag igenom fyra val jag gjorde när jag byggde databasen, det jag lade till utöver tabellerna och vad som skulle behöva ändras i en större miljö. Projektet är skrivet på engelska, så jag använder de engelska namnen på tabeller och kolumner.

## 1. `Library` har ett eget id

En rad i `Library` är ett spel som en användare äger. `user_id` och `game_id` är redan unika tillsammans, så de hade kunnat vara primärnyckel. Så gjorde jag i `GameGenres`.

Jag gav ändå `Library` ett eget `library_id`, eftersom `PlaySessions` pekar på tabellen. Då räcker det med en kolumn i stället för två i varje JOIN.

Nackdelen är att id:t inte hindrar att samma spel läggs till två gånger. Därför har tabellen också en UNIQUE-regel på `user_id` och `game_id`. Den gör att man bara kan ha ett spel på en plattform. Vill jag ändra på det behöver `platform_id` vara med i regeln.

## 2. Speltiden sparas inte, den räknas ut

Det finns ingen kolumn för total speltid. Varje spelsession är en rad i `PlaySessions`, och vyn `v_library_overview` lägger ihop minuterna. Alternativet hade varit en kolumn i `Library` som appen ökar för varje session.

Jag valde att räkna ut summan eftersom två sparade siffror kan sluta stämma med varandra. Nu finns siffran på ett ställe.

Priset är att summan räknas om varje gång biblioteket visas. Med väldigt många sessioner skulle jag spara totalen ändå.

## 3. Databasen kontrollerar reglerna själv

Betyget måste vara mellan 1 och 10, minuterna fler än 0, och `status` kan bara ha fyra värden. Alternativet hade varit att bara kontrollera det i Python.

Jag lade reglerna i databasen för att de då gäller oavsett vem som skriver till den. Det finns både en terminalapp och en webbsida, och den som kör SQL direkt i DBeaver går förbi båda.

Nackdelen är att en ENUM är svår att ändra. En ny status kräver en `ALTER TABLE`. Om listan ändrades ofta skulle jag göra den till en egen tabell, som `Genres` och `Platforms`.

## 4. Appen loggar in som `game_app`, inte som root

`schema.sql` skapar användaren `game_app`, som bara får läsa och ändra rader och anropa en lagrad procedur. Det enklaste hade varit att låta appen logga in som root.

Jag valde en egen användare för att ett fel i appen då inte kan ta bort tabeller. Alla frågor i appen använder dessutom `%s`, så det användaren skriver skickas som ett värde och aldrig som SQL.

Nackdelen är att `game_app` inte heller får skapa något nytt. Det märkte jag när jag lade till proceduren, som måste skapas av root eller genom att bygga om databasen.

## Det jag lade till utöver tabellerna

Jag lade till två vyer, en lagrad procedur och inloggning med lösenord.

Vyerna finns för att samma JOIN annars hade stått i flera frågor. Proceduren `p_get_game_stats` ger antal ägare och snittbetyg för ett spel. Den läser från vyn `v_game_stats`, så uträkningen finns på ett ställe.

Lösenorden sparas inte. Appen gör en hash med scrypt och ett slumpat salt, och bara den hamnar i `Users`. Alla testanvändare har samma lösenord, och det fungerar bara för att det är testdata.

## Om databasen användes i en större miljö

### Många fler användare och spel

Vyerna blir det första problemet, eftersom de räknar på alla rader varje gång. Med några tusen rader märks det inte, men med miljoner sessioner skulle biblioteket ta lång tid att visa.

Sökningen använder `LIKE` med `%` i början av texten. Då kan MySQL inte använda indexet på `title`, så varje sökning läser alla spel.

`developer` är sparad som text på varje spel. Med många spel borde det vara en egen tabell.

### Ett riktigt system med riktiga användare

- Lösenordet till `game_app` står i `schema.sql`. Det skulle behöva ligga utanför koden.
- Webbsidan har ingen https, så lösenordet skickas i klartext vid inloggning.
- Det finns ingen backup. All data ligger i en Docker-volym.
- `schema.sql` börjar med `DROP DATABASE`. Med riktig data skulle ändringar behöva göras med `ALTER TABLE`.
