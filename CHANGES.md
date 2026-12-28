# 2.5.0 - (28.12.26)
- add: it is now possible to manage absences (sickness and vacation). Absences are shown in the calendar chart and on the workouts page, workouts during an absence are grouped with it (#326)
- add: automatic month goal reduction for absences: month goals can be reduced in proportion to the number of absence days in the month. This can be enabled separately for sickness and vacation in the settings (#327)
- add: new API version v2.4.0: month goals now contain the reduced goal values and the number of absence days (#327)
- add: heart rate data is now also shown as a chart on the map alongside elevation and speed (#328)
- add: the map of a single workout now shows a bar with the active and pause phases of the workout (#330)
- add: calendar chart: days with workouts now show a tooltip listing the workouts. Clicking a workout opens the corresponding month on the workouts page, scrolls to the workout and highlights it (#331)
- add: improve year selection for calendar chart, month goals and annual statistics (#332)
- fix: heart-rate chart is working again (#325)
- fix: ensure leaflet-elevation dependencies are loaded from js bundle and not unpkg (#329)
- chore: update dependencies (#320)

# 2.4.0 - (18.11.26)
- add: equipment: date of purchase is no longer a mandatory input field (#321)
- add: equipment: it is now possible to mark equipment as owned or not owned (e.g. for rental equipment) (#322)
- add: search: allow to filter by equipment (#323)
- chore: update dependencies (#314)
- chore: a new version of GpxToImageRenderer (v1.2.0) is available

# 2.3.0 - (14.11.26)
- add: new API version v2.2.0 (#275)
- add: it is now possible to manage equipment such as bikes, clothes and custom equipment. Multiple equipment items can be connected to each workout and the equipment page offers per-item statistics (#275)
- add: it is also possible to manage presets for equipment items. Those presets can then be used when assigning equipment to workouts (#319)
- add: added advanced search filters (year, month, participants and distance) (#15)
- fix: show autocomplete suggestions below text fields (#316)
- chore: update dependencies (#303)

# 2.2.2 - (24.10.26)
- chore: update dependencies (including the certifi vulnerability fix)

# 2.2.1 - (16.10.26)
- fix: chart "speed per workout" no longer leads to server error (#317)
- fix: tile hunting and workout map: improve display of info items on small devices (#315)

# 2.2.0 - (13.10.26)
- BREAKING CHANGE: you must update your settings.json (new option "maxClusterColor" in section "tileHunting", see settings-example.json)
- add: planned tours can now also be filtered by the fact if they are private, shared with other users or shared by other users (#301)
- add: the month goal page now has a year selector for filtering the month goals (#305)
- add: new admin server statistics page (#311)
- add: show the size and corresponding tiles of the maximum cluster of your visited tiles (#308)
- add: allow to view elevation stats on mobile devices on workout/planned tour map (#307)
- fix: whitespaces at the start and end of name fields are now automatically removed (e.g. workout name, planned tour name, maintenance description, ...) (#306)
- fix: deleting a long-distance tour or a user now also deletes the corresponding gpx preview images (#312)
- fix: fitness workouts: the start time is now correctly prefilled in the edit form (#313)
- chore: update dependencies (#296)

# 2.1.2 - (13.09.26)
- fix: deletion of user now correctly deletes all associated data
- fix: split JavaScript library bundle into separate bundles to only load libraries when they are needed
- chore: update dependencies (#299)
- chore: a new version of GpxToImageRenderer (v1.1.0) is available

# 2.1.1 - (20.08.26)
- BREAKING CHANGE: you must update your settings.json (new option "userAgent" in section "gpxPreviewImages", see settings-example.json)
- fix: new option to set missing user agent when using GpxToImageRenderer for gpx preview images (#298)

# 2.1.0 - (04.08.26)
- BREAKING CHANGE: you must update your settings.json (new option "warmCachesOnStartup" in section "tileHunting", see settings-example.json)
- add: body weight tracking (#293)
- add: in addition to filter by years it is now possible to filter maps (tile hunting, tile hunting heatmap, all workouts, all planned tours) by a specific date range (#290)
- add: warm caches on startup (configurable via "tileHunting.warmCachesOnStartup" in settings.json, see settings-example.json) (#297)
- chore: update dependencies (#287)

# 2.0.2 - (24.07.26)
- fix: year filter and tile hunting map (#292)

# 2.0.1 - (19.07.26)
- fix: map not loading (#289)
- fix: clean stale years from year filter (#291)
- fix: date inputs no longer allow to use years before 2000 to avoid saving workouts with wrong dates due to typos (#291)

# 2.0.0 - (12.07.26)
- BREAKING CHANGE: SportTracker is no longer compatible with "georender". https://github.com/deadlocker8/GpxToImageRenderer is used insteaf. See README.md section "Enable GPX preview Images" for detailed information. 
- BREAKING CHANGE: You must update your settings.json (section "gpxPreviewImages" has completly changed see settings-example.json)
- add: significantly improved rendering speed of visited tiles in all maps by switching to vector-based geojson layer instead of tile-based image rendering. The externally shared tile hunting map (for use in OpenStreetMap based maps, e.g. https://bikerouter.de/) will still use tile-based images as this is the only supported type for those maps. (#256) 
- fix: improved long-distance tours responsiveness on small devices (#286)
- fix: long-distance tours: show actual driven distance instead of summed up planned distances
- fix: add login button to navbar for unauthenticated users
- chore: update dependencies (#285)

# 1.48.0 - (19.05.26)
- add: maintenance event form: prefill date input with current date (#284)
- add: filters are now moved to a sidebar that can be toggled via a filter button (#238)
- fix: gpx files are no longer accidentally deleted when using ctrl + enter to submit a workout form (#283)
- chore: update dependencies (#282)

# 1.47.0 - (13.03.26)
- chore: update dependencies (#280)
- chore: update to python 3.14 (#268)

# 1.46.0 - (02.01.26)
- add: new notification to remind about annual statistics as soon as year is over (#277)
- fix: year selectors now show all years in including the current year even if there are no workouts yet (#278)
- fix: automatically add new years to years filter and set them as initially selected (#279)
- fix: the year filter on tile hunting maps now works as expected (#279)
- chore: update dependencies (#267)

# 1.45.0 - (14.12.25)
- BREAKING CHANGE: you must update your settings.json (new option "timeout" in section "gpxPreviewImages", see settings-example.json)
- fix: workout overview: fix overlapping text on mobile (#270)
- fix: annual achievements: fix percentage if previous year has no values (#271)
- fix: annual achievements: do not show sum for longest workout and average speed (#272)
- fix: localization of error messages
- chore: update dependencies (#267)

# 1.44.0 - (21.10.25)
- BREAKING CHANGE: you must update your settings.json (new option "mapMinZoomLevel" in section "tileHunting", see settings-example.json)
- add: notification page: add button to dismiss all notifications (#262)
- add: annual achievements: show percentage difference to previous year (#263)
- add: new settings option to specify the minimum zoom level for tiles to be shown on the tile hunting map (#265)
- add: new chart: accumulated distance per day (#264)
- add: new chart: accumulated distance per month (#264)
- add: chart average speed: add range slider
- add: increased height of all charts
- chore: update dependencies (#266)
- chore: update georender (#266)
- chore: update to python 3.13 (#269)

# 1.43.1 - (28.09.25)
- fix: error message on saving new distance workout via api (#259)
- fix: best month notifications are now only send if the total distance/duration of a month relly is greater than any previous month (#258)
- fix: month goal notifications are now only send if the goal was not already reached in the same month before (#260)
- chore: update dependencies (#261)

# 1.43.0 - (01.09.25)
- add: show badge in navbar if started in debug mode (#246)
- add: longest workout achievement: show best 5 workouts on click (#247)
- add: new chart: workout hour heatmap (#245)
- add: redirect to long-distance tour map instead of all long-distance tours page after saving a long-distance tour
- add: notifications are now persisted and shown in a notification center (#250)
- add: your user settings now allow you to now choose which notifications should be sent via ntfy (#251)
- add: refactored all modules to a modulith structure (#254)
- add: new notification if longest workout is exceeded (#252)
- add: new notification if a month goal is reached (#253)
- add: new notification if the total distance/duration of a month is greater than any previous month (#257)
- add: it is now possible to add heart rate data for any workout (#248)
- fix: fix calculation of number of new visited tiles for workout
- fix: progress indicator on save is now correctly shown in workout forms (#249)
- fix: allow to open planned tour / long distance tour map if preview images are disabled in settings (#255)
- chore: update dependencies (#244)

# 1.42.0 - (01.08.25)
- add: redirect to planned tour map instead of edit page on click on specific tour on all panned tours map (#242)
- add: confirmation dialog when deleting users (#230)
- add: added user feedback on long-running actions + prevent sending the same form multiple times (#226)
- fix: custom workout fields of type integer and float are now saved correctly again (#239)
- fix: highlight selected year in annual achievements
- fix: page titles
- fix: improve responsiveness of button groups in planned tour form (#241)
- fix: improve responsiveness of button groups in fitness workout form (#241)
- chore: update dependencies (#237)

# 1.41.0 - (13.07.25)
- add: maintenances: allow to apply a custom field as distance filter (e.g. which bike) (#211)
- add: allow swagger ui to be used on production servers (#228)
- add: workout form: add suggestions for custom workout field values (#225)
- add: best month achievement: show best 5 months on click (#208)
- add: filter states are now saved in the database and therefore independent of the device and login session (#229)
- add: redirect to planned tour map instead of all planned tours page after saving a planned tour (#232)
- add: distance workout form: link planned tour: mark planned tours shared by other users (#231)
- add: tile hunting: new option to show also tiles that will be visited by planned tours (#234)
- add: improve year filter (#236)
- fix: planned tour map: link to editor no longer overlaps on small devices (#224)
- fix: charts: speed/duration per workout: start y-axis near min value instead of zero (#219)
- fix: annual achievements: remove duplicated HTML Tag bracket (#235)
- fix: filter: do not close dropdown on checkbox click (#233)
- fix: filter: hide unnecessary scroll bar on large displays
- chore: update dependencies (#221)

# 1.40.0 - (11.06.25)
- add: add support for long-distance tours (tours with multiple stages) (#209)
- add: planned tour: show number of possibly new visited tiles (#210)
- add: workout details page: show number of new visited tiles (#218)
- add: planned tours: show number of planned tours matching filters and total number (#217)
- add: planned tours: add button to open gpx in original editor (e.g. bikerouter) (#214)
- fix: invisible texts in modals (#213)
- fix: planned tours map / long-distance tours map: hide speed chart since there is no speed data (#216)
- fix: workout/planned tour map: highlight workout/planned tour in navbar (#215)
- fix: planned tour map: ignore quick filter and year filter (#220)
- chore: update dependencies (#207)

# 1.39.0 - (29.04.25)
- add: chart "number of new visited tiles per year": extend chart to show number of new visited tiles per year in total and separately per each workout type (#203)
- add: planned tour map: add checkbox to toggle visibility of max square of tile hunting (#204)
- add: calendar: add workout type quick filter (205)
- add: charts: add titles for charts that are based on a certain workout/participant/custom field/etc. (206)
- fix: charts: minimum year should only be calculated for current user
- chore: update dependencies (#202)

# 1.38.0 - (23.04.25)
- add: add example docker compose files and documentation on how to run via docker compose (#195)
- add: build libs.js and main.css in Dockerfile instead of checking them in (#196)
- add: new chart: number of new visited tiles per year per workout type (#175)
- add: planned tours: allow to view visited tiles and grid from tile hunting (#199)
- add: improved visualization of changelog on about page (#201)
- add: sort planned tours, participants, maintenances and custom workout fields naturally (#192)
- fix: distance workouts created via api now trigger maintenance reminders if limits are exceeded (#193)
- fix: escape string user inputs when displayed in frontend (#194)
- fix: maintenance reminders: only send notifications for maintenance reminders that share the same workout type as the workout created, edited or deleted (#198)
- fix: planned tours: newly created planned tours do not show an empty shared link anymore when opened in edit mode (#200)
- chore: update dependencies (#191)

# 1.37.0 - (01.04.25)
- add: show the size and corresponding tiles of the maximum square area that is completely covered by your visited tiles (#189)
- chore: update dependencies (#190)

# 1.36.0 - (30.03.25)
- add: SportTracker now includes all required javascript dependencies instead of relying on CDNs (#147)
- add: new chart that shows how often a workout was performed (based on th name) (#188)
- fix: gpx track is now correctly shown again in running and hiking forms (#187)
- chore: update dependencies (#186)

# 1.35.0 - (09.03.25)
- add: planned tours can now be filtered (#123)
- add: send notifications for maintenance reminders via ntfy (#168)
- add: tile hunting heatmap: new map where each tile will be colored according to the number of workouts that visited each tile (#184)
- add: chart "duration per workout" now also includes fitness workouts (#181)
- add: new chart: duration per month (#180)
- fix: missing y-axis title in all charts
- fix: gpx track download: add name to gpx metadata (#183)
- chore: update dependencies (#179)

# 1.34.0 - (17.02.25)
- add: new API version v2.1.0
- add: API: improve login/authorization handling (new post route /api/v2/login) (#174)
- add: SportTracker now allows to use .fit files to automatically prefill the workout form with data from the .fit file (e.g. duration, distance, etc.) (#178)
- fix: require fresh login for critical operations (e.g. everything in admin area or change of own password) (#174)
- fix: average heart rate was not shown in form (#177)
- chore: update dependencies (#173)

# 1.33.1 - (08.02.25)
- fix: fix quick filter state (prevents page load with old login session)

# 1.33.0 - (04.02.25)
- BREAKING CHANGE: Big refactoring for cleaner database structure. All data is automatically migrated upon start. (#160)
- BREAKING CHANGE: API v2.0.0 - Complete rewrite of the API (now available at /api/v2) (#166)
- add: workouts: new field to store the workout type (duration-based or repetition-based) (#158)
- add: workouts: new field to store one or more workout categories (arms, legs, core, etc.) (#159)
- add: single workout map: add option to only highlight new visited tiles (#144)
- add: tile hunting map: click on a bar in chart now opens the corresponding workout in a new browser tab (#171)
- add: update icons to google material symbols (#162)
- add: self-host icons (#162)
- fix: annual statistics: show flat trend icon if there was no increase or decrease for a certain value (#157)
- fix: maintenance events for fitness workouts now only show dates and time difference and no distances (#163)
- fix: maintenance reminders are now only allowed for distance-based workouts (#170)
- fix: charts are now shown correctly even if no workouts exist (#169)
- fix: sorting of planned tours (#172)
- chore: update dependencies (#164)
- chore: update dependencies (#167)
- chore: update georender (#161)

# 1.32.0 - (01.01.25)
- add: maintenance reminders: for each maintenance an optional reminder can be activated. If a maintenance exceeds the given reminder limit you will be notified in the navbar and on the maintenance page (#149)
- add: new track type "Workout" - In addition to the existing distance based track types a new type is now available that is duration based, e.g. for workouts (#152)
- add: new month goal type: duration month goal
- add: add formatted text for distance per year and distance per month chart (#155)
- add: chart: distance per participant: include distance travelled alone (#151)
- fix: add multiple month goals: end month is now included (#148)
- chore: update to python 3.12 (#150)
- chore: update dependencies

# 1.31.0 - (09.11.24)
- add: redesigned maintenance events page (grouped by type and description, show distances, show distance until today, ...) (#141)
- add: achievements page: show date for longest track and link to corresponding track (#146)
- add: tile hunting: new user settings option to allow access to your tile hunting map via share code (#136)
- fix: responsiveness of settings page (#140)
- fix: responsiveness of track form page (#140)
- fix: responsiveness of annual achievements modals (#140)
- fix: tile hunting map: the total number of visited tiles and the bar chart now correctly shows the visited tiles depending on the selected track types and years (#142)
- fix: track map: the elevation chart is now correctly displayed even if the gpx track does not contain elevation information for the first data points (#145)
- chore: update dependencies

# 1.30.0 - (25.09.24)
- BREAKING CHANGE: all uploaded gpx files are now stored in a folder called "data" instead of "uploads". All existing gpx files will be automatically migrated. Please adjust your docker volume mounts.
- add: gpx files are now stored in a zip to reduce file size
- add: planned tour preview images are stored in the same folder as the corresponding gpx file
- add: changed color of save buttons for track and planned tour forms to ensure they are not confused with the "create link" button
- add: improve file name on gpx download
- add: the changelog now also contains the release dates for each version
- add: added support for uploading .fit files for tracks and planned tours
- fix: tile hunting map: the total number of visited tiles and the bar chart now correctly shows the visited tiles depending on the selected track types and years
- chore: update dependencies

# 1.29.0 - (17.09.24)
- BREAKING CHANGE: you must update your settings.json (new section "tileHunting", see settings-example.json)
- add: gpx meta information is calculated only once and stored in database. CAUTION: The first start of SportTracker will take quite some time to calculate the gpx information for all uploaded gpx files.
- add: settings files are checked for missing entries upon server start
- add: tile hunting map (for details see README)
- chore: update dependencies

# 1.28.0 - (09.08.24)
- add: search: add pagination on bottom
- add: show edit button for track and planned tour map
- add: planned tour overview: clicking on number of linked tracks opens a modal with all linked tracks
- add: performance improvement: gpx meta info is calculated only once per gpx track and then cached
- add: delete previous gpx track when new one is uploaded
- chore: update dependencies

# 1.27.0 - (04.08.24)
- add: allow tracks to be linked to a planned tour
- fix: improve page load performance for track overview
- chore: update dependencies

# 1.26.1 - (28.07.24)
- fix: annual statistics: round average number of tracks
- fix: line break long shared links on mobile devices
- fix: hide navbar toggler on mobile devices if not logged in
- fix: shared tracks/planned tours: set title and meta description

# 1.26.0 - (26.07.24)
- add: tracks and planned tours can now be shared via public links
- add: moved calendar chart from chart overview to navbar menu entry "analytics"
- fix: improve calendar responsiveness

# 1.25.0 - (17.07.24)
- add: maintenance events: show distance since last event with same description

# 1.24.0 - (23.06.24)
- add: map: add toggle button to switch between tracks and planned tours
- fix: errors during generation of preview image for a planned tour no longer prevents saving a planned tour
- chore: update dependencies

# 1.23.0 - (21.05.24)
- BREAKING CHANGE: you must update your settings.json (new section "gpxPreviewImages", see settings-example.json)
- add: planned tours: show preview images
- add: planned tours: open map on click on preview image
- chore: update dependencies

# 1.22.1 - (20.05.24)
- fix: calculation of annual statistics

# 1.22.0 - (19.05.24)
- add: added annual statistics page
- add: planned tours: open map in click on preview image
- fix: improve search page if there are no search result
- chore: update dependencies

# 1.21.0 - (07.05.24)
- add: planned tours now allow to specify their arrival and departure method (e.g. by car, by train, ...)
- add: planned tours now allow to specify their direction (e.g. single, roundtrip, ...)
- add: if a new planned tour is shared with you or an existing shared planned tour is modified, they will be marked with a notification
- fix: sort planned tours by name ascending
- chore: update dependencies

# 1.20.0 - (27.04.24)
- add: planned tours can be shared with other users

# 1.19.0 - (27.04.24)
- add: grouped navbar entries
- add: update icon for hiking
- add: easter eggs
- fix: only allow gpx files to be uploade for tracks and planned tours
- fix: responsiveness for maintenance events page
- fix: responsiveness for track form page
- fix: responsiveness for gpx form
- fix: truncate long usernames
- chore: update dependencies

# 1.18.0 - (22.04.24)
- add: maintenance events: show distance since event
- add: show icon for each navbar entry and headline
- add: split username and settings in navbar
- add: add icon for each input field
- add: add icon for each button
- fix: debug log messages for all CRUD methods
- chore: update dependencies

# 1.17.0 - (17.04.24)
- add: it is now possible to track maintenance events for each sport type
- add: extended dummy data generator
- fix: month names on search results page are now localized
- chore: update dependencies

# 1.16.1 - (01.04.24)
- fix: year/month select: improve usability on mobile devices
- fix: map: overflowing buttons
- fix: chart "duration per track" and chart "speed per track": some track names were not shown even if two tracks existed

# 1.16.0 - (26.03.24)
- add: year and month select on tracks page
- add: map: improve year filter options (do not reload page after single year is selected)
- chore: update dependencies

# 1.15.1 - (17.03.24)
- fix: track delete button does not work
- fix: month goal delete button does not work

# 1.15.0 - (16.03.24)
- add: add quick filter buttons for track types on track page
- add: add quick filter buttons for track types on month goal page
- add: add quick filter buttons for track types on search page
- add: add quick filter buttons for track types and years on map page
- add: new chart "speed per track"
- add: show confirmation dialogs on deletion of tracks, gpx files, month goals, custom fields and participants
- fix: broken search page and improve responsiveness
- fix: custom fields: show display name for type instead of enum name on settings page
- fix: month goal distance: inputs not prefilled if german is activated
- fix: gpx upload
- chore: update dependencies

# 1.14.0 - (09.03.24)
- add: track overview: toggle months by swiping left or right
- add: improve track overview (added icons, re-organize cards, improve text and icons on mobile devices)
- fix: track overview: map link is clickable again
- chore: update dependencies

# 1.13.0 - (28.02.24)
- add: it is now possible to specify participants for each track
- add: custom track fields: prevent usage of reserved or already used names
- add: improved responsiveness for different screen sizes
- add: track overview: only show current month and hide hotkey tip on small screens
- add: added tests
- chore: update dependencies

# 1.12.0 - (15.02.24)
- add: map: added button to collapse/expand legend
- fix: map: sort track legend by date
- fix: map: allow to fully zoom out
- chore: update dependencies

# 1.11.0 - (14.02.24)
- add: new track type "Hiking"
- add: show hint that arrow keys can be used to toggle between months
- BREAKING CHANGE: (automatic) database migration required for this release (see README.md)!
- chore: update dependencies

# 1.10.0 - (12.02.24)
- add: new chart: year calendar
- add: api: return id of created track or month goal
- add: new api route to upload a gpx track for an existing track
- add: new api route to fetch all existing tracks
- fix: set missing file extension for gpx download
- chore: update dependencies

# 1.9.2 - (09.02.24)
- fix: chart duration per track
- fix: achievement for month goal streak: fix calculation of streak
- ci: added code formatter and linter "ruff"
- ci: added type checker "mypy"

# 1.9.1 - (31.01.24)
- fix: wrong date localization at beginning of year
- fix: achievement for month goal streak: fix calculation of streak
- fix: achievement for month goal streak: current month should be added to streak if all goals are reached even if month is not over yet
- fix: edit track: distance input not prefilled
- fix: add missing grouping separator for large numbers
- chore: update dependencies

# 1.9.0 - (14.01.24)
- add: localize dates, numbers and maps
- chore: update dependencies

# 1.8.0 - (25.01.24)
- add: license, readme and screenshots
- add: dummy data generator
- add: improved chart and track chooser styling

# 1.7.2 - (11.01.24)
- fix: new track page not opening

# 1.7.1 - (07.01.24)
- fix: CORS errors

# 1.7.0 - (07.01.24)
- add: gpx files can be uploaded and attached to a track
- add: gpx files can be viewed on an interactive map
- add: show an elevation chart for gpx tracks on map
- add: show a speed chart for gpx tracks on map
- add: a single gpx track on map will be shown with "hotline" feature (green to red gradient along the track showing the speed)
- add: automatically join multiple track and segments in gpx files to allow them to be shown on map

# 1.6.1 - (28.12.23)
- fix: overlapping data points in chart for average speed
- fix: calculation of month goal streak achievement
- fix: ordering of changelog entries

# 1.6.0 - (23.12.23)
- add: search for tracks by name
- add: jump to month and year after editing/creating a track

# 1.5.1 - (11.12.23)
- fix: improved form input field size for durations
- fix: allow month goals to be created before 2023

# 1.5.0 - (28.11.23)
- add: values shown for each track in track list are now configurable in user settings
- fix: sort case-insensitive
- fix: prevent deletion of admin user

# 1.4.2 - (26.11.23)
- fix: custom field form

# 1.4.1 - (26.11.23)
- fix: track edit page

# 1.4.0 - (26.11.23)
- BREAKING CHANGE: replaced special track classes with single class and custom fields
- add: new chart: average speed (bar chart)
- add: new chart: distance per custom field (pie chart)
- add: new chart: duration per track name
- add: allow bulk creation of month goals
- add: autocomplete for already used track names in new track form
- add: new about page with changelog

# 1.3.0 - (21.11.23)
- fix: charts: fill missing years and months
- fix: charts: fixed clipped legend
- fix: charts: cast number to int/float
- fix: deletion of month goals

# 1.2.0 - (19.11.23)
- add: localization for achievements
- add: new chart: distance per bike
- fix: improve date conversion

# 1.1.0 - (18.11.23)
- add: added achievements page
- fix: only show data for current user in charts

# 1.0.0 - (18.11.23)
- add: initial release