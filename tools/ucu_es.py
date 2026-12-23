"""Spanish for the Unique Custom Upholstery site. Keys are whole pieces of text on the English pages; gen_ucu.py stops if one is missing."""
import re
KEEP = {'Unique Custom Upholstery', 'Unique', 'Custom Upholstery', '727-916-1620', 'Tarpon Springs, FL 34689', 'Instagram', '@uniquecustomupholstery', 'uniquecustomupholstery.net',
        '©', '2026', 'I', 'II', 'III', 'IV', '01', '02', '03', 'CNC', '59 × 39″', '5.0', '…', 'Tarpon Springs · Florida', 'Tarpon Springs, Florida', 'Google', 'Boatwork', 'English', '★★★★★',
        'Chris B.', 'Hector G.', 'Dustin T.', 'Cj P.', 'Alexandra S.', 'Brice A.'}
ES = {
'Skip': 'Saltar', 'Marine · Automotive · Tarpon Springs': 'Marino · Automotriz · Tarpon Springs', 'Home': 'Inicio', 'Portfolio': 'Portafolio', 'Pricing & contact': 'Precios y contacto',
'Unique Custom Upholstery · Luxury Marine Upholstery · Tarpon Springs, FL': 'Unique Custom Upholstery · Tapicería marina de lujo · Tarpon Springs, FL',
'Luxury custom marine upholstery, automotive interiors, CNC quilting and embroidery in Tarpon Springs, Florida. Call or text 727-916-1620 for pricing.': 'Tapicería marina de lujo a la medida, interiores automotrices, acolchado CNC y bordado en Tarpon Springs, Florida. Llame o envíe un mensaje al 727-916-1620 para precios.',
'Marine interiors,': 'Interiores marinos,', 'made to measure.': 'hechos a la medida.',
'Custom seats, cushions and quilted panels for boats and cars, cut, stitched and fitted in our Tarpon Springs shop.': 'Asientos, cojines y paneles acolchados a la medida para botes y autos, cortados, cosidos y ajustados en nuestro taller de Tarpon Springs.',
'Request pricing': 'Solicitar precio', 'View the portfolio': 'Ver el portafolio', 'Scroll': 'Deslice', 'The craft': 'El oficio',
'Comfort you can see.': 'Comodidad que se ve.', 'Quality you can feel.': 'Calidad que se siente.',
'From a single helm seat to a complete interior, every piece is patterned to your boat, sewn in marine-grade materials and finished with precise CNC stitching that stays straight, even and true.': 'Desde un solo asiento de timón hasta un interior completo, cada pieza se diseña para su bote, se cose con materiales de grado marino y se termina con costura CNC precisa, recta y uniforme.',
'See recent work': 'Ver trabajos recientes', 'Marine upholstery': 'Tapicería marina',
"Helm and captain's chairs, bench and leaning-post seats, sun pads, bolsters, coaming pads and cushions in marine-grade vinyl.": 'Sillas de timón y de capitán, bancas, asientos de apoyo, colchonetas para sol, respaldos, protectores de borda y cojines en vinilo de grado marino.',
'Automotive & carts': 'Autos y carritos de golf', 'Car, truck and golf-cart seats, door panels and inserts, stitched to match the factory look or your own.': 'Asientos, paneles de puerta e insertos para autos, camionetas y carritos de golf, cosidos como los de fábrica o a su gusto.',
'CNC quilting & embroidery': 'Acolchado CNC y bordado', 'Diamond, honeycomb and channel quilting by CNC machine, plus names and logos stitched right into the seat.': 'Acolchado en diamante, panal y canales con máquina CNC, además de nombres y logotipos bordados directamente en el asiento.',
'Our best work': 'Nuestros mejores trabajos', 'Fresh from': 'Recién salido', 'the shop.': 'del taller.', 'Our most-liked videos, straight from our Instagram.': 'Nuestros videos con más “me gusta”, directo de Instagram.', 'Full portfolio': 'Portafolio completo', 'View on Instagram': 'Ver en Instagram',
'Diamond': 'Diamante', 'Honeycomb': 'Panal', 'Channel': 'Canales', 'Double diamond': 'Doble diamante', 'CNC sewing service': 'Servicio de costura CNC', 'Perfect quilting,': 'Acolchado perfecto,', 'panel after panel.': 'panel tras panel.',
'Our large-format CNC template machine sews panels up to 59 × 39 inches, so every stitch is the same length and every line lands where it should, from the first panel to the last. We also sew for other upholstery shops and makers.': 'Nuestra máquina CNC de gran formato cose paneles de hasta 59 × 39 pulgadas, para que cada puntada mida lo mismo y cada línea quede en su lugar, del primer panel al último. También cosemos para otros talleres de tapicería y fabricantes.',
'Panel size': 'Tamaño del panel', 'Precision stitching': 'Costura de precisión', 'Marine': 'Marino', 'Grade materials': 'Materiales de grado marino', 'Custom': 'A la medida', 'Every pattern': 'Cada diseño',
'Reviews': 'Reseñas', 'What boat owners': 'Lo que dicen', 'say about us.': 'nuestros clientes.', 'What customers': 'Lo que dicen', 'say about the work.': 'nuestros clientes.',
'Every one of our Google reviews is five stars. Here are a few of them in the customers’ own words.': 'Todas nuestras reseñas en Google son de cinco estrellas. Aquí tiene algunas, traducidas del inglés.',
'13 reviews on Google, December 2026': '13 reseñas en Google, diciembre de 2026', 'Read all Google reviews': 'Leer todas las reseñas en Google', 'See us on Boatwork': 'Vernos en Boatwork',
'Read on Google': 'Leer en Google', 'Read on Boatwork': 'Leer en Boatwork', 'Google review': 'Reseña de Google', 'Rated 5 out of 5': 'Calificación de 5 de 5',
'“Fernando is a true professional! He guided me through the process…”': '«¡Fernando es un verdadero profesional! Me guio durante todo el proceso…»',
'“…help to select the perfect color and design for my boat.”': '«…ayuda para elegir el color y el diseño perfectos para mi bote.»',
'“Excellent service and the best custom interior hands down.”': '«Excelente servicio y, sin duda, el mejor interior a la medida.»',
'“If you want it done perfectly, come see Fernando. Great prices and perfect work.”': '«Si lo quiere perfecto, venga a ver a Fernando. Muy buenos precios y trabajo perfecto.»',
'“It came out 10 times better than I could’ve imagined.”': '«Quedó 10 veces mejor de lo que hubiera imaginado.»',
'“…marine upholstery that I thought was too far gone everything came out phenomenal…”': '«…tapicería marina que yo creía perdida, todo quedó fenomenal…»',
'How it works': 'Cómo funciona', 'From first photo': 'De la primera foto', 'to final fit.': 'al ajuste final.', 'Send a photo': 'Envíe una foto', "Text us your seat or panel and what you'd like done.": 'Mándenos un mensaje con su asiento o panel y lo que desea.',
'Get your price': 'Reciba su precio', 'We quote the work, materials and timing.': 'Cotizamos el trabajo, los materiales y el tiempo.', 'Choose the details': 'Elija los detalles', 'Vinyl, color, thread and stitch pattern.': 'Vinilo, color, hilo y diseño de costura.',
'Crafted in our shop': 'Hecho en nuestro taller', 'Patterned, cut, CNC-stitched and sewn in our shop.': 'Diseñado, cortado y cosido con CNC en nuestro taller.', 'Pricing': 'Precios', "Let's make your boat": 'Hagamos que su bote sea', 'unique.': 'único.',
'Every job is custom, so pricing starts with a quick photo and a few details.': 'Cada trabajo es a la medida, así que el precio empieza con una foto y unos detalles.', 'Text a photo': 'Enviar una foto',
'Custom marine upholstery, automotive interiors, CNC sewing, quilting and embroidery.': 'Tapicería marina a la medida, interiores automotrices, costura CNC, acolchado y bordado.', 'Visit': 'Visite', 'Call or text': 'Llame o escriba',
'Pricing & Contact · Unique Custom Upholstery · 727-916-1620': 'Precios y contacto · Unique Custom Upholstery · 727-916-1620',
'Request pricing for custom marine or automotive upholstery, CNC quilting or embroidery. Call or text Unique Custom Upholstery at 727-916-1620.': 'Solicite precio para tapicería marina o automotriz, acolchado CNC o bordado. Llame o escriba a Unique Custom Upholstery al 727-916-1620.',
"Every project is custom. Tell us what you have in mind and send a photo, and we'll come back with a price.": 'Cada proyecto es a la medida. Cuéntenos su idea y envíe una foto, y le responderemos con un precio.',
'Your name': 'Su nombre', 'Phone': 'Teléfono', 'Project': 'Proyecto', 'Boat seats & cushions': 'Asientos y cojines de bote', 'Complete boat interior': 'Interior completo de bote', 'Car or truck seats': 'Asientos de auto o camioneta', 'Golf-cart seats': 'Asientos de carrito de golf',
'CNC quilting / sewing service': 'Servicio de acolchado / costura CNC', 'Embroidery': 'Bordado', 'Something else': 'Otra cosa', 'Boat or vehicle': 'Bote o vehículo', 'e.g. 2019 Sea Hunt 25': 'ej. Sea Hunt 25 2019', 'What would you like done?': '¿Qué le gustaría hacer?',
'Number of seats or cushions, colors, stitch pattern (diamond, channel…), timing': 'Cantidad de asientos o cojines, colores, diseño de costura (diamante, canales…), fechas', 'Text my request': 'Enviar mi solicitud', 'Call 727-916-1620': 'Llamar al 727-916-1620',
'"Text my request" opens a text message to 727-916-1620 with your details filled in, so you can attach photos before you send it. On a computer, copy the message below and text it, or give us a call.': '"Enviar mi solicitud" abre un mensaje de texto al 727-916-1620 con sus datos ya escritos, para que pueda adjuntar fotos antes de enviarlo. En una computadora, copie el mensaje que aparece abajo y envíelo por texto, o llámenos.',
'Reach us': 'Contáctenos', 'Location': 'Ubicación', 'Tip': 'Consejo', 'Photos of the old seat from the front, side and underneath help us price it fast.': 'Las fotos del asiento viejo de frente, de lado y por debajo nos ayudan a cotizar rápido.',
'Portfolio · Unique Custom Upholstery · Tarpon Springs, FL': 'Portafolio · Unique Custom Upholstery · Tarpon Springs, FL',
'Custom marine and automotive upholstery, CNC quilting and embroidery from Unique Custom Upholstery in Tarpon Springs, Florida.': 'Tapicería marina y automotriz a la medida, acolchado CNC y bordado de Unique Custom Upholstery en Tarpon Springs, Florida.',
'Our work': 'Nuestro trabajo', 'More of our work': 'Más de nuestro trabajo', 'Our most popular projects first: seats, cushions, panels and quilting, straight from our Instagram.': 'Primero los proyectos más populares: asientos, cojines, paneles y acolchados, directo de nuestro Instagram.',
'Seats, cushions, panels and quilting from our shop, straight from our Instagram.': 'Asientos, cojines, paneles y acolchados de nuestro taller, directo de nuestro Instagram.', 'All': 'Todo', 'Photos': 'Fotos', 'Videos': 'Videos', 'Portfolio pages': 'Páginas del portafolio',
'← Prev': '← Anterior', '← Previous': '← Anterior', 'More work →': 'Más trabajos →', 'Next →': 'Siguiente →', 'Follow on Instagram · @uniquecustomupholstery': 'Síganos en Instagram · @uniquecustomupholstery', 'Like what you see?': '¿Le gusta lo que ve?', 'Get pricing': 'Pida un precio', 'for your project.': 'para su proyecto.',
"Send a photo and a few details and we'll get back to you.": 'Envíe una foto y unos detalles y le responderemos.', 'Recent work from the shop': 'Trabajo reciente del taller', 'Main': 'Principal', 'Show': 'Mostrar',
}
SCRIPT = {'Please add your name and phone number.': 'Por favor escriba su nombre y teléfono.', 'Pricing request (website)': 'Solicitud de precio (sitio web)', 'Name: ${': 'Nombre: ${', 'Phone: ${': 'Teléfono: ${', 'Project: ${': 'Proyecto: ${', 'Boat/vehicle: ': 'Bote/vehículo: ', 'Details: ': 'Detalles: '}
PAT = [(r'Portfolio · Page (\d+) of (\d+)', r'Portafolio · Página \1 de \2'), (r'Portfolio · Page (\d+) · (.*)', r'Portafolio · Página \1 · \2'), (r'(Custom marine and automotive .*?\.) Page (\d+) of (\d+)\.', None)]
missing = set()
def t(s):
    k = s.strip()
    if not k or k in KEEP or re.fullmatch(r'[\d\s]+', k): return s
    if k in ES: return s.replace(k, ES[k])
    for p, r in PAT:
        m = re.fullmatch(p, k)
        if m: return re.sub(p, r, k) if r else f'{ES[m[1]]} Página {m[2]} de {m[3]}.'
    missing.add(k); return s
def page(h):
    parts = re.split(r'(<script.*?</script>|<style.*?</style>)', h, flags=re.S); out = []
    for p in parts:
        if p.startswith('<script'):
            for a, b in SCRIPT.items(): p = p.replace(a, b)
            out.append(p); continue
        p = re.sub(r'>([^<>]+)(?=<)', lambda m: '>' + t(m[1]), p)
        p = re.sub(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)"', lambda m: m[1] + t(m[2]) + '"', p)
        p = re.sub(r'((?:placeholder|aria-label)=")([^"]*)"', lambda m: m[1] + t(m[2]) + '"', p)
        p = re.sub(r'href="/((?:portfolio|contact)/[^"]*)?"', lambda m: f'href="/es/{m[1] or ""}"', p)
        out.append(p)
    return ''.join(out).replace('<html lang="en">', '<html lang="es">')
