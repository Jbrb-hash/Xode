from datetime import datetime  # Datum- en tijdwaarden ophalen.

#this is something
def time(dk):  # Huidige tijd als tekst teruggeven.
  nu = datetime.now()  # Huidige datum en tijd ophalen.
  return nu.strftime("%H:%M:%S")  # Uur, minuut en seconde formatteren.


def date(sdg):  # Huidige datum als tekst teruggeven.
  nu = datetime.now()  # Huidige datum en tijd ophalen.
  return nu.strftime("%d-%m-%Y")  # Dag, maand en jaar formatteren.


def both(sdg):  # Huidige datum en tijd als tekst teruggeven.
  nu = datetime.now()  # Huidige datum en tijd ophalen.
  return nu.strftime("%d-%m-%Y %H:%M:%S")  # Datum en tijd formatteren.