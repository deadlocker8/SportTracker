document.addEventListener('DOMContentLoaded', function()
{
    const container = document.getElementById('pauseChart');
    if(container === null || workoutPhases === null)
    {
        return;
    }

    __renderPauseChart(container, workoutPhases);
});

function __renderPauseChart(container, workoutPhases)
{
    const phases = workoutPhases.phases.map(phase => ({
        ...phase,
        start: Date.parse(phase.startTime),
        end: Date.parse(phase.endTime)
    }));

    const startTime = phases[0].start;
    const endTime = phases[phases.length - 1].end;
    const totalDuration = endTime - startTime;
    if(totalDuration <= 0)
    {
        return;
    }

    const bar = container.querySelector('.pause-chart-bar');
    for(const phase of phases)
    {
        let tooltip;
        if(phase.isPause)
        {
            tooltip = `${pauseChartLocale.pause}: ${phase.durationFormatted}<br>${phase.startDistanceFormatted}`;
        }
        else
        {
            tooltip = `${pauseChartLocale.active}: ${phase.durationFormatted}<br>${phase.startDistanceFormatted} - ${phase.endDistanceFormatted}`;
        }
        tooltip += `<br>${phase.startTimeFormatted} - ${phase.endTimeFormatted}`;

        const element = document.createElement('div');
        element.classList.add('pause-chart-segment', phase.isPause ? 'pause-chart-pause' : 'pause-chart-active');
        element.style.left = ((phase.start - startTime) / totalDuration * 100) + '%';
        element.style.width = ((phase.end - phase.start) / totalDuration * 100) + '%';
        element.setAttribute('data-bs-toggle', 'tooltip');
        element.setAttribute('data-bs-title', tooltip);
        bar.appendChild(element);
        new bootstrap.Tooltip(element, {html: true});
    }

    container.querySelector('.pause-chart-start').textContent = phases[0].startTimeFormatted;
    container.querySelector('.pause-chart-end').textContent = phases[phases.length - 1].endTimeFormatted;
    container.querySelector('.pause-chart-active-value').textContent = workoutPhases.totalActiveDurationFormatted;
    container.querySelector('.pause-chart-pause-value').textContent = `${workoutPhases.totalPauseDurationFormatted} (${workoutPhases.numberOfPauses}×)`;
}
