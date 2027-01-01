"""
Apart help-script voor het filesystem-systeem.

Gebruik:
    from help import help
    help()

    # of direct starten:
    # python help.py
"""


def help():
    print(
        r"""
==================== Help ====================
                    beta

Algemene syntax:
    library.command argument[waarde]

Algemene commando's:
    help                         Toon dit helpmenu
    exit                         Sluit de terminal
    import script[pad]           Importeer een script

Filesystem-commando's:

    Hoofdmap & navigatie:
        filesystem.root pad[pad]           Zet de hoofmap (bv. USB-stick)
        filesystem.pwd                     Toon hoofmap + map waar je in zit
        filesystem.cd pad[pad]             Ga een map in (.. = omhoog, / = hoofmap)
        filesystem.home                    Ga terug naar de hoofmap

    Mappen:
        filesystem.mkdir pad[pad]
        filesystem.makedir pad[pad]
        filesystem.folder pad[pad]

    Bestanden:
        filesystem.touch pad[pad]
        filesystem.create pad[pad]

    Schrijven:
        filesystem.write pad[pad] inhoud[waarde]
        filesystem.write_file pad[pad] inhoud[waarde]

    Lezen:
        filesystem.read pad[pad]
        filesystem.read_file pad[pad]
        filesystem.cat pad[pad]

    Bestandslijst:
        filesystem.ls pad[pad]
        filesystem.list pad[pad]

    Kopiëren:
        filesystem.copy bron[pad] doel[pad]
        filesystem.cp bron[pad] doel[pad]

    Verplaatsen:
        filesystem.move bron[pad] doel[pad]
        filesystem.mv bron[pad] doel[pad]
        filesystem.rename bron[pad] doel[pad]

    Verwijderen:
        filesystem.delete pad[pad]
        filesystem.remove pad[pad]
        filesystem.rm pad[pad]

    Controleren:
        filesystem.exists pad[pad]
        filesystem.check pad[pad]

    Extra:
        filesystem.info pad[pad]           Type, grootte en datum
        filesystem.trash                   Toon de prullenbak
        filesystem.restore pad[pad]        Zet iets terug uit de prullenbak
        filesystem.empty_trash             Maak de prullenbak leeg

Opmerking:
    Alle paden blijven strikt binnen de hoofmap.
    Een pad zonder / is relatief aan de map waar je nu in zit.
    Een pad met / ervoor begint bij de hoofmap, bv. /documenten/tekst.txt
    Engelse argumentnamen werken ook: path, content, source, destination.
    Verwijderen vraagt eerst om bevestiging en gaat naar de prullenbak.

================================================
"""
    )

