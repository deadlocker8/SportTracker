const HEART_RATE_MATCHING_TOLERANCE_MS = 15 * 1000;
const MILLIS_PER_HOUR = 60 * 60 * 1000;

function enableHeartRateChart(settings)
{
    settings.heart = 'disabled';
    settings.handlers = ['Distance', 'Time', 'Altitude', 'Slope', 'Speed', 'Acceleration', Promise.resolve({HeartRate: createHeartRateHandler})];
}

function createHeartRateHandler()
{
    return {
        name: 'heart',
        unit: 'bpm',
        // values are injected by injectHeartRateIntoGeoJson()
        coordinateProperties: ['heart'],
        // null instead of NaN, otherwise leaflet-elevation fills missing values with values of the previously shown track
        pointToAttr: (point) => Number.isFinite(point.meta.heart) ? point.meta.heart : null,
        scale: {
            axis: 'y',
            position: 'left',
            scale: {min: -1, max: +1},
            tickPadding: 25,
            labelX: -30,
            labelY: -8,
        },
        path: {
            label: L._('Heart rate'),
            yAttr: 'heart',
            scaleX: 'distance',
            scaleY: 'heart',
        },
        tooltip: {
            chart: (item) => L._('Heart rate') + ': ' + Math.round(item.heart) + ' bpm',
            marker: (item) => Math.round(item.heart) + ' bpm',
            order: 1
        }
    };
}

function fetchHeartRateData(heartRateUrl)
{
    return fetch(heartRateUrl)
        .then(response => response.ok ? response.json() : null)
        .catch(() => null);
}

/*
 * Heart rate timestamps and the workout start time are stored as local wall-clock time without time zone,
 * whereas GPX timestamps are UTC. Therefore, all local timestamps are parsed as if they were UTC and the offset
 * to the GPX timestamps is determined by comparing the workout start time with the first GPX timestamp (rounded to full hours).
 *
 * Adds the matched heart rate values as "coordinateProperties.heart" to the track.
 */
function injectHeartRateIntoGeoJson(geojson, heartRateData)
{
    if(!heartRateData)
    {
        return;
    }

    const track = geojson.features.find(feature => feature.geometry.type === 'LineString');
    const gpxTimes = track?.properties.coordinateProperties?.times;
    if(!gpxTimes)
    {
        return;
    }

    const startTime = parseLocalTimestampAsUtc(heartRateData.startTime);
    const offset = Math.round((startTime - Date.parse(gpxTimes[0])) / MILLIS_PER_HOUR) * MILLIS_PER_HOUR;
    const heartRateTimes = heartRateData.timestamps.map(parseLocalTimestampAsUtc);

    // gpx times and heart rate times are both sorted, therefore the nearest heart rate sample index only moves forward
    let index = 0;
    track.properties.coordinateProperties.heart = gpxTimes.map(gpxTime =>
    {
        const time = Date.parse(gpxTime) + offset;
        while(index < heartRateTimes.length - 1 && Math.abs(heartRateTimes[index + 1] - time) <= Math.abs(heartRateTimes[index] - time))
        {
            index++;
        }
        return Math.abs(heartRateTimes[index] - time) <= HEART_RATE_MATCHING_TOLERANCE_MS ? heartRateData.values[index] : null;
    });
}

function parseLocalTimestampAsUtc(timestamp)
{
    return Date.parse(timestamp + 'Z');
}
