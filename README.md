# photo-time-check

When could this photo have been taken? Compare **what the file says** (its camera clock and GPS time) with **what
the shadows say** (where the sun must have been), and test a claimed time against both.

**Try it in your browser:** [huggingface.co/spaces/Ghongha007/photo-time-check](https://huggingface.co/spaces/Ghongha007/photo-time-check).
The photo is read in your browser and not uploaded anywhere. [This link](https://huggingface.co/spaces/Ghongha007/photo-time-check?demo)
runs an invented example.

> **This tests a time; it doesn't prove one.** Metadata can be wrong, edited or removed, and most social media strip
> it. A shadow check is only as good as the place, the date and your measurement of the shadow.

## What it does

1. **What the file says.** Choose a photo (JPEG, PNG or WebP) and the page reads its Exif metadata: the camera's date
   and time and its time zone offset if recorded, the GPS date and time (which is in UTC, and can be the time of an earlier fix), the GPS position, the
   direction the camera faced, the camera model and the software that last wrote the file. One click copies the GPS
   position, the date and, if the file records one and the field is empty, the time zone offset into the check. The
   camera and GPS times are tested automatically, at the moment the file records, along with any claimed time.
2. **What the shadows say.** Give the place (coordinates or a Google Maps or OpenStreetMap link), the local date, the
   time zone (an offset like +03:00 or a name like Africa/Nairobi, which follows daylight saving), and a shadow you
   measured: its compass direction, the height of the object and the length of its shadow, or both. The page finds
   every time of day that fits, within your margins.
3. **The result.** The times that fit; for each time tested, whether it fits and by how far it misses; a chart of
   the sun's height through the day; and a compass with the sun's path and the measured shadow. Download the charts
   as a PNG, or copy a link that reruns the check with the same form inputs. The link holds whatever is in the form,
   including any position, date or time zone copied from the photo's metadata, but not the photo or the camera and GPS
   times read from it.

## How it works

- **Sun position:** the NOAA solar position equations, for every minute of the day. A shadow points directly away
  from the sun, so its direction gives the sun's compass direction (azimuth), and the ratio of an object's height to
  its shadow's length gives the sun's height (elevation). The maths is the same as the shadow diagram in
  [osint-visuals](https://github.com/Ghongha007/osint-visuals), and the tests check that both give the same sun
  positions (to a millionth of a degree, at 400 random places and times).
- **Time zones:** offsets are used as given. Zone names are looked up with the browser's own time zone database, so
  daylight saving is applied for the date.
- **Metadata:** a small reader for the Exif block in JPEG, PNG and WebP files, written for this tool. It reads only
  the time and place fields, checks every read against the file's length, and shows everything as text.

## Limits

- No correction is made for atmospheric refraction, so results within about 3° of the horizon are rough. Because
  refraction lets the sun be seen while its computed height is up to about 0.8° below the horizon, the sun is counted
  as up from there; windows can therefore start a few minutes earlier than in the osint-visuals diagram.
- The object casting the shadow must be vertical and the ground level. Measuring the direction from a photo means
  matching it to satellite imagery; give a margin you are confident of.
- Near the equator, direction alone can fit for hours. Shadow length alone usually fits two times of day, one before
  and one after solar noon.
- The camera clock is whatever the camera was set to, often with no time zone. The GPS time is usually more reliable,
  but it can be missing or stale. Both can be edited.
- Only Exif metadata in JPEG, PNG and WebP files is read; HEIC files and XMP-only metadata are not.
- A fit means a time is consistent with the shadow. A time that doesn't fit is strong evidence against it, if the
  place, date, time zone and measurement are right (true north, a vertical object on level ground, no lens or
  perspective distortion).

## Run it yourself

It is a static page with no libraries: open `index.html` through any local web server, for example
`python3 -m http.server`, and visit <http://localhost:8000>. The page makes no network requests while you use it.

## Tests

```
node --test tests/
```

The tests compare the sun positions with the Python shadow-diagram script, check time zones and a daylight-saving
day, check the times that fit a known example, and run the metadata reader on JPEG, PNG, WebP and big-endian files,
on a file with no metadata, on 3,000 randomly damaged or cut-short copies, and on a file with HTML hidden in its
fields, which must be escaped for display. The test files contain invented metadata only.
`build/` has the scripts that make them.

## Licence

MIT. Made by [OSINT JOURNO](https://github.com/OSINT-JOURNO).

## Related

- [osint-visuals](https://github.com/Ghongha007/osint-visuals): a publication-ready shadow diagram from the same maths
- [aitrace](https://github.com/Ghongha007/aitrace): check what an image or video file says about how it was made
- [video-keyframes](https://github.com/Ghongha007/video-keyframes): sharp frames from each scene, for reverse image search
- [aircraft-shortlist](https://github.com/Ghongha007/aircraft-shortlist): candidate military aircraft types to compare, from a photo
- [id-decoder](https://github.com/Ghongha007/id-decoder): what a ship or aircraft identifier tells you
