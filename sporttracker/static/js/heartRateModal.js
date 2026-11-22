let plotlyLoadingPromise = null;

function loadPlotly()
{
    if(window.Plotly)
    {
        return Promise.resolve(true);
    }

    if(plotlyLoadingPromise)
    {
        return plotlyLoadingPromise;
    }

    plotlyLoadingPromise = new Promise(function(resolve)
    {
        const script = document.createElement('script');
        script.src = document.body.dataset.plotlyUrl;
        script.onload = function()
        {
            plotlyLoadingPromise = null;
            resolve(Boolean(window.Plotly));
        };
        script.onerror = function()
        {
            plotlyLoadingPromise = null;
            resolve(false);
        };
        document.head.appendChild(script);
    });

    return plotlyLoadingPromise;
}

document.addEventListener('DOMContentLoaded', function()
{
    let buttonsHeartRateModal = document.querySelectorAll('.button-heart-rate-modal');
    for(const element of buttonsHeartRateModal)
    {
        element.addEventListener('click', function()
        {
            const plotlyLoading = loadPlotly();
            const workoutId = element.dataset.workoutId;
            const chartContainer = document.getElementById('heart-rate-chart-container-' + workoutId);
            chartContainer.innerHTML = '';
            const progressSpinner = document.getElementById('heart-rate-modal-progress-spinner-' + workoutId);
            progressSpinner.classList.toggle('hidden', false);
            const statisticsContainer = document.getElementById('heart-rate-modal-statistics-' + workoutId);
            statisticsContainer.classList.toggle('hidden', true);

            const modal = document.getElementById('heart-rate-modal-' + workoutId);
            modal.addEventListener('shown.bs.modal', async event =>
            {
                const url = element.dataset.url;
                let xhr = new XMLHttpRequest();
                xhr.open('GET', url);
                xhr.onload = async function()
                {
                    if(xhr.status === 200)
                    {
                        let response = JSON.parse(xhr.response);
                        document.getElementById('heart-rate-modal-min-' + workoutId).innerText = response.min;
                        document.getElementById('heart-rate-modal-max-' + workoutId).innerText = response.max;
                        document.getElementById('heart-rate-modal-average-' + workoutId).innerText = response.average;

                        if(await plotlyLoading)
                        {
                            createHeartRateChart(chartContainer, response);
                        }
                        else
                        {
                            chartContainer.innerText = document.body.dataset.plotlyError;
                        }

                        progressSpinner.classList.toggle('hidden', true);
                        statisticsContainer.classList.toggle('hidden', false);
                    }
                };
                xhr.send();
            })
            new bootstrap.Modal(modal).show();
        });
    }
});

function createHeartRateChart(chartContainer, response)
{
    const data = [
        {
            x: response.timestamps,
            y: response.values,
            type: 'scatter',
            marker: {
                color: '#DC3545'
            },
        },
    ];

    const plotlyLayout = {
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        xaxis: {
            type: 'date',
            color: '#FFFFFF',
            automargin: true,
            showgrid: false,
        },
        yaxis: {
            title: {
                text: 'BPM',
            },
            rangemode: 'tozero',
            tickformat: '.0f',
            showline: true,
            color: '#FFFFFF'
        },
        barmode: 'group',
        legend: {
            font: {
                color: '#FFFFFF'
            }
        }
    }

    const plotlyConfig = {
        responsive: true,
        displayModeBar: false
    };

    Plotly.newPlot(chartContainer, data, plotlyLayout, plotlyConfig);
}