import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// leaflet-ui
import 'leaflet-ui/dist/leaflet-ui.css';
import 'leaflet-ui/dist/leaflet-ui.js';

// togeojson (required by leaflet-elevation, would be loaded from unpkg otherwise)
import * as toGeoJSON from '@tmcw/togeojson';

// leaflet-elevation
import '@raruto/leaflet-elevation/dist/leaflet-elevation.css'
import '@raruto/leaflet-elevation/dist/leaflet-elevation.js'
import '@raruto/leaflet-elevation/libs/leaflet-hotline.js'
import '@raruto/leaflet-elevation/libs/leaflet-gpxgroup.js'

// leaflet-elevation handlers (would be loaded via dynamic import relative to the script location otherwise)
// only these handlers are available, therefore the "handlers" option must not reference any others (see initElevationChartSettings)
import {Distance} from '@raruto/leaflet-elevation/src/handlers/distance.js'
import {Time} from '@raruto/leaflet-elevation/src/handlers/time.js'
import {Altitude} from '@raruto/leaflet-elevation/src/handlers/altitude.js'
import {Speed} from '@raruto/leaflet-elevation/src/handlers/speed.js'

// leaflet-easybutton
import 'leaflet-easybutton/src/easy-button.css'
import 'leaflet-easybutton/src/easy-button.js'

window.L = L
window.toGeoJSON = toGeoJSON

Object.assign(L.Control.Elevation, {Distance, Time, Altitude, Speed});
