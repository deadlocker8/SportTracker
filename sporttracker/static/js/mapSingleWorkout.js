document.addEventListener('DOMContentLoaded', function()
{
    const tileHuntingCheckboxes = document.getElementsByClassName('tileHuntingCheckbox');
    for(let i = 0; i < tileHuntingCheckboxes.length; i++)
    {
        tileHuntingCheckboxes[i].addEventListener('change', function()
        {
            window.location.href = tileHuntingCheckboxes[i].dataset.url;
        });
    }

    initMap();
});

function initMap()
{
    let map = initMapBase();

    if(gpxUrl === null)
    {
        return;
    }


    const checkBoxEnableTileHunting = document.getElementById('tileHuntingEnableTiles');
    if(checkBoxEnableTileHunting !== null && checkBoxEnableTileHunting.checked)
    {
        initTileHuntingVectorLayer(map, tileApiUrl, isGridActive);
    }

    map.on('plugins_loaded', function(e)
    {
        fixElevationLegendLayout();

        L.Control.Elevation.include({
            _initHotLine: function(layer)
            {
                let prop = typeof this.options.hotline == 'string' ? this.options.hotline : 'elevation';
                return this.options.hotline ? this.import(this.__LHOTLINE)
                                                  .then(() =>
                                                  {
                                                      layer.eachLayer((trkseg) =>
                                                      {
                                                          if(trkseg.feature.geometry.type != "Point")
                                                          {
                                                              // START MODIFICATION: extract speed data for hotline
                                                              let speedData = [];
                                                              for(let i = 0; i < this._data.length; i++)
                                                              {
                                                                  let entry = this._data[i];
                                                                  speedData.push([entry.latlng.lat, entry.latlng.lng, entry.speed]);
                                                              }
                                                              // END MODIFICATION: extract speed data for hotline

                                                              let line = L.hotline(speedData, {
                                                                  min: isFinite(this.track_info[prop + '_min']) ? this.track_info[prop + '_min'] : 0,
                                                                  max: isFinite(this.track_info[prop + '_max']) ? this.track_info[prop + '_max'] : 1,
                                                                  palette: {
                                                                      0.0: '#008800',
                                                                      0.5: '#ffff00',
                                                                      1.0: '#ff0000'
                                                                  },
                                                                  weight: 5,
                                                                  outlineColor: '#000000',
                                                                  outlineWidth: 1
                                                              }).addTo(this._hotline);
                                                              let alpha = trkseg.options.style && trkseg.options.style.opacity || 1;
                                                              trkseg.on('add remove', ({type}) =>
                                                              {
                                                                  trkseg.setStyle({opacity: (type == 'add' ? 0 : alpha)});
                                                                  line[(type == 'add' ? 'addTo' : 'removeFrom')](trkseg._map);
                                                                  if(line._renderer)
                                                                  {
                                                                      line._renderer._container.parentElement.insertBefore(line._renderer._container, line._renderer._container.parentElement.firstChild);
                                                                  }
                                                              });
                                                          }
                                                      });
                                                  }) : Promise.resolve();
            }
        });

        const elevationSettings = initElevationChartSettings('speed', 'disabled', false);
        if(heartRateUrl === null)
        {
            L.control.elevation(elevationSettings).addTo(map).load(gpxUrl);
            return;
        }

        enableHeartRateChart(elevationSettings);
        loadTrackWithHeartRate(L.control.elevation(elevationSettings).addTo(map));
    });
}

function loadTrackWithHeartRate(controlElevation)
{
    const gpxPromise = fetch(gpxUrl).then(response => response.text());

    Promise.all([gpxPromise, fetchHeartRateData(heartRateUrl)]).then(([gpxText, heartRateData]) =>
    {
        controlElevation._parseFromString(gpxText).then(geojson =>
        {
            injectHeartRateIntoGeoJson(geojson, heartRateData);
            controlElevation.load(JSON.stringify(geojson));
        });
    });
}
