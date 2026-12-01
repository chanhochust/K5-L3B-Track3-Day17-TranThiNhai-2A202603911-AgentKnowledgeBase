<!-- C0: graph-nexus-timeline-react-api, graph-nexus-timeline-js-api, graph-nexus-timeline-js-events, graph-nexus-timeline-js-timeline-basics, graph-nexus-timeline-js-migration, graph-nexus-timeline-js-time-series-charts, graph-nexus-timeline-react-heatmap, graph-nexus-timeline-js-getting-started, graph-nexus-timeline-js-entities, graph-nexus-timeline-react-state-management, graph-nexus-timeline-react-markers, graph-nexus-timeline-react-time-series-charts, graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-scales, graph-nexus-timeline-react-getting-started, graph-nexus-timeline-react-timeline-basics, graph-nexus-timeline-react-handling-events, graph-nexus-timeline-react-events, graph-nexus-timeline-js-scales, graph-nexus-timeline-js-updating-data, graph-nexus-timeline-react-accessibility, graph-nexus-timeline-react-export, graph-nexus-timeline-react-font-icons, graph-nexus-timeline-js-accessibility, graph-nexus-timeline-react-migration, graph-nexus-timeline-react-entities, graph-nexus-timeline-js-export, graph-nexus-timeline-js-font-icons, graph-nexus-timeline-js-handling-events, graph-nexus-timeline-js-markers, graph-nexus-timeline-js-handling-data, graph-nexus-timeline-react-instance-methods -->
# Graph Nexus Timeline SDK Documentation

This cluster covers the Graph Nexus Timeline JavaScript SDK, which provides time-based visualization components for web applications. The documentation includes both vanilla JavaScript and React implementations, covering core concepts like entities and events, visualization features such as time series charts and heatmaps, and customization through scales, markers, and styling options.

## Key facts

- Nexus Timeline is a JavaScript library that displays timelines of entities (persistent actors like people, phone numbers, or bank accounts) and linked events as time-based data visualizations [graph-nexus-timeline-js-timeline-basics, graph-nexus-timeline-react-timeline-basics]
- Graph Nexus can be installed with `npm install graph-nexus` or `yarn add graph-nexus` [graph-nexus-timeline-js-getting-started]
- The vanilla JavaScript API uses `createTimeline(componentDefinition)` or `createTimeline('my-timeline')` to create a Timeline within a DOM element [graph-nexus-timeline-js-api, graph-nexus-timeline-js-getting-started]
- The React component is imported from `graph-nexus/react` and accepts `data`, `options`, `on`, `onReady`, `className`, and `style` props [graph-nexus-timeline-react-api, graph-nexus-timeline-react-getting-started]
- Timeline data uses `entities` and `events` properties, with events containing `entityIds` and `time` values [graph-nexus-timeline-js-getting-started, graph-nexus-timeline-react-getting-started]
- The Timeline sets its height and width to its parent element's size, or to 100px when the parent has no dimensions [graph-nexus-timeline-js-api, graph-nexus-timeline-js-getting-started, graph-nexus-timeline-react-getting-started]
- Horizontal dragging or scrolling pans the timeline, vertical scrolling zooms the timeline, and dragging with Shift zooms to a marquee range [graph-nexus-timeline-js-timeline-basics, graph-nexus-timeline-react-timeline-basics]
- Entity properties include `color`, `lineWidth`, `labelColor`, `glyph`, and `fadeOutsideRange` for styling customization [graph-nexus-timeline-js-entities]
- EntityType properties let multiple entities share customization, with support for `baseType` inheritance and a `default` type that cannot have a `baseType` [graph-nexus-timeline-js-entities]
- The `groupBy` property on an EntityType creates nested entity groups using values from each entity's `data` object [graph-nexus-timeline-js-entities]
- Entity glyphs are circles displayed alongside labels: `Entity.glyph` adds glyphs to entity labels, `EntityType.typeGlyph` adds glyphs to entity type labels, and `EntityType.glyph` adds glyphs to all entity labels within an entity type [graph-nexus-timeline-js-entities]
- Event properties include `color` and `lineWidth`, with EventType objects allowing multiple events to share customization through the `type` property [graph-nexus-timeline-js-events]
- EventType objects support `color`, `fontIcon`, and `baseType` properties for inheritance [graph-nexus-timeline-js-events]
- The default event type is configured with the key `default`, supplies unspecified event properties, and cannot have a `baseType` [graph-nexus-timeline-js-events]
- Event summaries combine event joins or event lines using the most used color of their contained events, and handlers receive `targetType` as `'eventSummary'` and `eventIds` containing all summarized event IDs [graph-nexus-timeline-js-events]
- Time series charts visualize continuous time series data over a recorded period, sharing the timeline's scale and aligning data points with displayed events [graph-nexus-timeline-js-time-series-charts, graph-nexus-timeline-react-time-series-charts]
- The `timeSeriesCharts` data property defines charts with `color` and `data`, while the `timeSeriesCharts` timeline option accepts `sizePercent` and `position` (example values: `100` and `'bottom'`) [graph-nexus-timeline-js-time-series-charts, graph-nexus-timeline-react-time-series-charts]
- TimeSeriesChart styling properties include `color`, `labelColor`, `fillAreaAlpha`, and `lineStyle` [graph-nexus-timeline-js-time-series-charts, graph-nexus-timeline-react-time-series-charts]
- The `timeSeriesChartStacks` data property groups charts by stack labels using `chartIds`, and stacked charts show only the stack label without individual chart labels [graph-nexus-timeline-js-time-series-charts, graph-nexus-timeline-react-time-series-charts]
- Time series charts are hidden when scale wrapping is applied [graph-nexus-timeline-js-time-series-charts, graph-nexus-timeline-react-time-series-charts]
- Heatmap view aggregates individual events into cells spanning periods of time and appears when the active range contains more than 100 events by default [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- The `heatmapThreshold` option changes the default event count that triggers heatmap view [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- The `heatmapDirection` option supports `any` (default), `from`, and `to` for controlling displayed entity and event connections [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- Heatmap cells use underlying event colors by default, or entity colors when events have no assigned color, with alpha based on event count or Heatmap Values [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- The `heatmapValue` option selects a custom value from the Event object's `data` instead of event count for determining cell colors [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- The `heatmapColor` options configure the heatmap color scheme [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- The `heatmapPadding` and `showLines` options provide additional heatmap styling [graph-nexus-timeline-js-heatmap]
- Calling `timeline.reveal(ids)` keeps specified events visible in heatmap view, and `revealHeatmapAlpha` fades entity rows without revealed events; event folds are unavailable when using `reveal` [graph-nexus-timeline-js-heatmap, graph-nexus-timeline-react-heatmap]
- Markers flag a specific time or time range with a vertical line crossing all visible entities, inheriting colors and text size from `scales` options by default [graph-nexus-timeline-react-markers]
- Markers are passed through the Timeline `markers` prop and remain separate from the entity/event `data` prop [graph-nexus-timeline-react-markers]
- Marker styling properties include `color`, `fontIcon`, and `labelColor` [graph-nexus-timeline-react-markers]
- Scale dates and times use US English format by default, with `dateOrder` and `twelveHourClock` providing basic adjustments [graph-nexus-timeline-react-scales]
- The `dateTimeFormats` option configures formatting for different scale zoom levels and wrapping options using formatting codes and literal characters [graph-nexus-timeline-react-scales]
- Format codes `f` through `fffffffff` select one through nine fractional-second digits, while `t` and `tt` select localized short and full AM/PM names [graph-nexus-timeline-react-scales]
- The `dateTimeNames` option configures month names, weekday names, and AM/PM symbols [graph-nexus-timeline-react-scales]
- Nexus Timeline scale wrapping supports `day`, `week`, `month`, and `year` intervals for positioning events by recurring parts of their timestamps [graph-nexus-timeline-react-scales]
- The `day` wrapping option uses a one-day scale and positions events by hour of day, `week` uses a one-week scale and positions by time since start of week, `month` uses a 31-day scale, and `year` uses a one-year scale [graph-nexus-timeline-react-scales]
- Timeline methods include `destroy()` to free allocated resources, `export(options)` to export PNG images returning `Promise<ExportResult>` with blob URL or error, and `fit()` to fit events and time-series chart points into viewport including wrapped time range [graph-nexus-timeline-js-api, graph-nexus-timeline-react-api]
- The `getEntity(entityId)`, `getEvent(eventId)`, `getEntityPosition(entityId)`, and `getEventPosition(eventId)` methods return copies or position objects, with `null` when items are absent or not shown; position methods are beta [graph-nexus-timeline-react-api]
- The `getInRangeItems(options)` method returns entity and event ID maps for the current range, with `focus` option defaulting to `true` [graph-nexus-timeline-js-api, graph-nexus-timeline-react-api]
- The `focus(focusIds)` method restricts displayed items and connections to focused entities or events, while focused events keep their linked entities in focus [graph-nexus-timeline-js-api]
- The vanilla JavaScript API uses `timeline.set(data)` to add data and `timeline.on('click', clickHandler)` for interaction handlers [graph-nexus-timeline-js-getting-started]
- The React wrapper calls `set(data)` when the `data` prop reference changes [graph-nexus-timeline-react-api, graph-nexus-timeline-react-state-management]
- The `onReady(timeline: Timeline) => void` callback receives the Timeline instance after creation and is preferred over a component ref [graph-nexus-timeline-react-api]
- The React `style` prop is merged with 100% width and height defaults, and the `on` prop attaches handlers such as `click` and `range` [graph-nexus-timeline-react-api]
- Graph Nexus compares `data` and `options` prop references on every render using referential equality [graph-nexus-timeline-react-state-management]
- Timeline React data should use `data={{ entities, events }}` instead of individual data props [graph-nexus-timeline-react-state-management]
- Nested Timeline data changes require creating new ancestor objects before passing the new `data` prop; changing a nested property requires recreating all ancestors in the data object hierarchy [graph-nexus-timeline-react-state-management]
- The example uses Parcel 2.3.2 and @babel/core ^7.0.0 with start script `parcel index.html -p 1234` [graph-nexus-timeline-js-getting-started]
- Create React App can create a React application with `npx create-react-app ~/path/to/project` or `npx create-react-app ~/path/to/project --use-npm` [graph-nexus-timeline-react-getting-started]

## Contradictions

None found.

---

<!-- C1: graph-nexus-api-signatures, graph-nexus-basics-map-mode, graph-nexus-basics-combos, graph-nexus-best-practices-asynchronous-javascript, graph-nexus-features-combos-concepts, graph-nexus-best-practices-troubleshooting, graph-nexus-features-aggregate-links, graph-nexus-basics-layout-basics, graph-nexus-features-graph-engine, examples-view3d, graph-nexus-features-self-links, examples-suppliernetwork, graph-nexus-features-3d-view, graph-nexus-about-accessibility, graph-nexus-integrations-webgl, graph-nexus-best-practices-cross-origin-images-cors, graph-nexus-best-practices-coding-and-testing-tips, examples-aggregatedlinks -->
# Graph Nexus SDK Core Functionality and Integration

This cluster covers the fundamental APIs, visualization modes, and technical requirements of the Graph Nexus JavaScript SDK. It spans essential concepts like combos (grouped nodes), 3D visualization, accessibility features, layout algorithms, and WebGL rendering, along with practical guidance on asynchronous operations, troubleshooting, and cross-origin resource handling.

## Key facts

- GraphNexus API signatures are shipped in graph-nexus.d.ts, methods returning a Promise also accept a trailing callback, GraphNexus.create accepts target/component/timeline definitions and returns a component Promise, GraphNexus.createTimeline returns a Timeline synchronously, GraphNexus.components has type IdMap<Chart | TimeBar | Timeline>, GraphNexus.info returns version/mode/webgl/wasm values with wasm true when layouts and measures run in WebAssembly, GraphNexus.mode accepts 'auto'/'webgl'/'canvas', and Chart.load accepts ChartData or Item[] returning Promise<void> [graph-nexus-api-signatures]
- Map mode requires Leaflet.js loaded before showing the map (bundled version in ./map directory recommended), throws exception for versions older than 1.3.4, draws map with warning for 1.3.4-1.9.0 and newer than 1.9.1, positions nodes using pos object's latitude/longitude properties, hides nodes without pos attribute, and uses OpenStreetMap as default tile provider when url has no template [graph-nexus-basics-map-mode]
- A combo combines multiple nodes into a single combined node, chart.combo().combine() auto-assigns IDs prefixed '_combo_' for nodes and '_combolink_' for links, assigning parentId creates combo hierarchies (serialized charts cannot load in Nexus <5.1), chart.combo().uncombine() moves child nodes out only when combo has no parent and deletes empty combos automatically, and combos are created closed by default unless open: true is set [graph-nexus-basics-combos]
- Combo concepts for Nexus 4.0+: underlying level ignores combos and considers only non-combo nodes/links (items cannot be parents), top level ignores anything inside combos (items cannot be children), chart.each() iterates underlying level by default, chart.each({ items: 'toplevel' }, callback) iterates top-level nodes/links/combos, and chart.each({ items: 'all' }, callback) iterates every item [graph-nexus-features-combos-concepts]
- Nexus asynchronous methods return a Promise, .then() accepts callbacks for resolved/rejected promises supporting chains, async keyword makes functions asynchronous with await pausing until promise resolves/rejects, getters chart.options()/chart.viewOptions()/chart.map().options()/timebar.options()/timebar.range() return objects synchronously while setters return Promise, ES6 Promise support requires polyfills like Promise.js/ES6-promise/Native Promise Only, and the API does not support promisifyAll() [graph-nexus-best-practices-asynchronous-javascript]
- GraphNexus.info() reports Nexus version and WebGL/Canvas rendering, GraphNexus.setSize() should be used for resizing (not DOM/jQuery to avoid scaling issues), blank chart often caused by container with no size requiring explicit height, SVG files should define width/height attributes or be optimized with SVGO, and Firefox hardware acceleration can blur HTML5 Canvas font rendering on Windows [graph-nexus-best-practices-troubleshooting]
- Aggregate links (beta) groups links between node/combo pairs via aggregateLinks option (true for all links or { aggregateBy: 'type' } for link d.type property), supports aggregateByDirection: true with default arrowheads when child links have them, aggregate link id1/id2 always in alphanumeric order, link-aggregation event fires on create/update/delete providing change/links/aggregateByValue/id/id1/id2 and must bind with chart.on before data load, and chart.getAggregateInfo() returns aggregation info or null for nodes [graph-nexus-features-aggregate-links]
- Layouts: chart.layout() accepts layout name as first argument, Organic is default for chart.layout() and chart.expand() (force-directed placing connected nodes closer), Sequential arranges nodes across hierarchical levels (customizable with level/top options), Radial arranges generations in concentric rings (customizable with top/level options), and Lens places highly connected nodes centrally and is default layout inside open combos [graph-nexus-basics-layout-basics]
- Graph Engine powers analysis features separately from rendering, analyzes subsets without displaying every item, integrated requiring no extra files, GraphNexus.getGraphEngine() creates instance, graph.load(data) loads LinkChart data, graph.load(chart.serialize()) loads serialized chart, graph.degrees() performs degrees computation, and can be used in any JavaScript environment including NodeJS [graph-nexus-features-graph-engine]
- Self links connect node to itself, disabled by default (Nexus discards on load), enabled via chart.options({ selfLinks: true }), created by assigning same node ID to id1/id2 properties, a1 end appears on left side while a2 appears on upper side, off property specifies offset from default position (zero/unspecified centers link at upper-left glyph), multiple self links spaced apart like multiple links between standard nodes, cannot be dragged even when links property allows link dragging, and components/neighbours functions include self links in results [graph-nexus-features-self-links]
- 3D view enabled with chart.options({ view3d: true }) followed by force layout, nodes accept optional z coordinate (default z: 0), chart.camera() returns camera while chart.camera(values, { animate, time }) changes yaw/pitch/focal/targetX/targetY/targetZ properties, camera focal default is 1500 world units (smaller values produce stronger perspective), zoom('fit') moves pivot to middle and can increase focal but never moves closer than last explicit focal, 3D interactions are background left-drag rotates/right-drag or shift-drag pans/Alt-drag marquee selects/wheel and double-click zoom/navigation arrows rotate 22.5°, organic/tweak/structural place nodes in 3D while radial/lens use concentric spheres and hierarchy/sequential use cone trees, and view3d object supports fog (default false)/shading (default false)/labelMinRadius (default 0) [graph-nexus-features-3d-view]
- Nexus does not support many WCAG 2.0 and Section 508 non-visual accessibility requirements, supports Esc to cancel dragging/Del to delete selected/arrow keys to move selected/Space to play timebar/Ctrl+A to select all by default, chart/JavaScript events can create additional keyboard shortcuts, chart/HTML element events require chart focus to fire, chart.serialize can be parsed into text version for text readers/text-to-speech, does not have built-in text-to-speech, chart.layout time option can synchronize animation with audio soundtrack, and ping function adds animated effect that should be optional for users sensitive to flashing [graph-nexus-about-accessibility]
- GraphNexus.webGLSupport() checks minimum WebGL requirements, Nexus 3.5+ uses WebGL by default requiring browser hardware acceleration, GraphNexus.mode("canvas") switches WebGL off when called before chart creation, Nexus 4.3+ provides overview window in WebGL mode for large charts, WebGL supported by Firefox 43+/Chrome 45+ on all platforms/Safari 9+/iOS Safari 8.4+/Edge, does not work from file system (requires web server), converts SVGs to bitmaps with 256x256px maximum reducing sharpness when zoomed, and may not support Windows laptops with AMD switchable graphics on Chrome or VMs with low-quality drivers [graph-nexus-integrations-webgl]
- CORS prevents Nexus from running in WebGL mode when pages run from file system instead of web server, cross-origin images may not appear on charts or be included in chart.toDataURL()/chart.export() output, restrictions affect node images/glyph images/font icons/map tiles, Nexus retries cross-origin image loading with crossorigin HTML attribute set, GraphNexus.corsAdapter() changes crossorigin attribute value, marks image as missing and throws SecurityError if still cannot load, and remote servers can authorize Nexus by returning Access-Control-Allow-Origin header [graph-nexus-best-practices-cross-origin-images-cors]

## Contradictions

None found.

---

<!-- C2: graph-nexus-installing-using-graph-nexus-with-plain-javascript, site, graph-nexus-api, graph-nexus-installing-installing-graph-nexus, graph-nexus-installing-using-graph-nexus-with-rollup, graph-nexus-installing-using-graph-nexus-with-webpack, graph-nexus-about-performance, graph-nexus-basics-chart-basics, graph-nexus-basics-loading-data, graph-nexus-integrations-third-party-libraries, graph-nexus-installing-upgrading, graph-nexus-best-practices-resizing-components, graph-nexus-about-security, graph-nexus-timeline-js-docs, graph-nexus-timeline-react-docs, graph-nexus-basics-architecture -->
# Graph Nexus JavaScript SDK Installation and Architecture

This cluster covers the installation, setup, and architectural foundations of the Graph Nexus JavaScript SDK, a network charting and timeline visualization library with no runtime dependencies. The documentation explains how to integrate Nexus into various build toolchains (plain JavaScript, Webpack, Rollup), upgrade between versions, and understand its security model and performance characteristics. It also provides an overview of the chart basics, data loading patterns, and the relationship between the Nexus component and JavaScript controller.

## Key facts

- Nexus ships as a single npm package `graph-nexus` distributed as `graph-nexus-1.0.0.tgz` with no runtime dependencies [graph-nexus-installing-installing-graph-nexus]
- The package contains ES modules, a CommonJS build, a UMD bundle, TypeScript typings, React/Vue/Angular wrappers, and bundled `assets/` [graph-nexus-installing-installing-graph-nexus]
- Projects install with `npm install file:./graph-nexus-1.0.0.tgz` [graph-nexus-installing-installing-graph-nexus]
- ES modules import with `import GraphNexus from 'graph-nexus';` and CommonJS imports with `const GraphNexus = require('graph-nexus');` [graph-nexus-installing-installing-graph-nexus]
- Framework wrappers are exposed at `graph-nexus/react`, `graph-nexus/vue`, and `graph-nexus/angular` [graph-nexus-installing-installing-graph-nexus]
- Nexus must not be publicly available when stored in source control according to Obfuscation Requirements [graph-nexus-installing-using-graph-nexus-with-plain-javascript, graph-nexus-installing-using-graph-nexus-with-webpack]
- Nexus includes extra dependencies for map mode and PDF export [graph-nexus-installing-using-graph-nexus-with-plain-javascript, graph-nexus-installing-using-graph-nexus-with-rollup]
- Map mode uses Leaflet with OpenStreetMap tiles by default, which ships inside the package and loads only when a chart switches to a map [site, graph-nexus-integrations-third-party-libraries]
- PDF export uses PDFKit and can also use SVG-to-PDFKit [graph-nexus-integrations-third-party-libraries]
- GraphNexus is the entry point for creating components and global helpers with 16 referenced symbols [graph-nexus-api]
- Chart methods are available on chart instances returned by `GraphNexus.create()` with 69 referenced symbols [graph-nexus-api]
- `GraphNexus.create({ container: 'div1' })` creates a chart asynchronously and must finish before calling other chart functions [graph-nexus-basics-chart-basics, graph-nexus-basics-loading-data]
- `chart.load()` loads specified data and deletes all other chart data [graph-nexus-basics-loading-data]
- `chart.merge()` adds new items or modifies existing items, replacing properties when item IDs already exist [graph-nexus-basics-loading-data]
- `chart.expand()` runs a merge followed by a layout, with the layout specifiable in options [graph-nexus-basics-loading-data]
- Nexus provides seven automatic layouts: organic, hierarchy, sequential, radial, lens, structural, and tweak [site]
- Chart.expand.options.layout.fix has the default value 'adaptive' [graph-nexus-api]
- Chart.layout.options.consistent has the value true [graph-nexus-api]
- Nexus only accepts data in JSON format with no automatic data-conversion tool [graph-nexus-basics-loading-data]
- Nexus has Canvas, WebGL, and automatic rendering modes, with the default 'auto' mode recommended [graph-nexus-about-performance]
- Nexus major versions use the x.0 format, release roughly once a year, and may contain breaking changes in exceptional cases [graph-nexus-installing-upgrading]
- Nexus minor versions use formats such as x.1 and x.2, release regularly throughout the year, and contain backwards-compatible features and fixes [graph-nexus-installing-upgrading]
- `GraphNexus.info()` shows information about the current Nexus environment [graph-nexus-installing-upgrading]
- Recommended npm upgrade replaces the existing tarball, runs `npm uninstall nexusgraph`, installs with `npm install file:./graph-nexus-1.0.0.tgz`, and verifies with `node -p 'require("graph-nexus").info()'` [graph-nexus-installing-upgrading]
- Nexus 6.10 or later uses the recommended `graph-nexus-<version>.tgz` npm package method [graph-nexus-installing-upgrading]
- Nexus 6.9 or earlier installations using `graph-nexus.umd.js` are legacy installations [graph-nexus-installing-upgrading]
- Nexus chart and time bar components adapt to the size of their parent DOM element [graph-nexus-best-practices-resizing-components]
- A Nexus component will not render when its container has CSS `display: none`, `width = 0`, or `height = 0` [graph-nexus-best-practices-resizing-components]
- `GraphNexus.fullScreenCapable()` checks whether fullscreen mode is supported [graph-nexus-best-practices-resizing-components]
- `GraphNexus.toggleFullScreen()` toggles fullscreen mode for a specified DOM element [graph-nexus-best-practices-resizing-components]
- Nexus core has no third-party dependencies and does not natively send data to remote servers [graph-nexus-about-security]
- Nexus does not track user data or persist data in local storage [graph-nexus-about-security]
- Nexus source code is obfuscated and minified before distribution [graph-nexus-about-security]
- Nexus does not extend base JavaScript prototypes, define global variables, or depend on third-party libraries [graph-nexus-basics-architecture]
- Nexus architecture consists of a Nexus component and a JavaScript controller, where the deployed component sends function calls to the controller and receives events from it [graph-nexus-basics-architecture]

## Contradictions

None found.

---

<!-- C3: graph-nexus-installing-using-graph-nexus-with-react, graph-nexus-integrations-vue-reference, graph-nexus-integrations-react-reference, graph-nexus-installing-using-graph-nexus-with-angular, graph-nexus-integrations-angular-reference, graph-nexus-installing-using-graph-nexus-with-vue, graph-nexus-basics-time-bar, examples-advancednodestyles, graph-nexus-basics-events-basics, graph-nexus-timeline-js-graph-nexus-integration, graph-nexus-features-fonts-and-font-icons, graph-nexus-installing-graph-nexus-and-typescript, graph-nexus-timeline-react-graph-nexus-integration, graph-nexus-features-node-and-combo-styling -->
# Graph Nexus Framework Integration and Component Architecture

This cluster documents the Graph Nexus JavaScript SDK's integration with modern frontend frameworks (React, Vue, Angular) and core visualization components. It covers installation workflows, TypeScript support, component APIs across frameworks, event handling patterns, styling systems, and integration with the Nexus Timeline library for synchronized timeline-graph visualizations.

## Key facts

- Nexus requires a current Node.js LTS for all framework integrations [graph-nexus-installing-using-graph-nexus-with-react, graph-nexus-installing-using-graph-nexus-with-angular, graph-nexus-installing-using-graph-nexus-with-vue]
- The package is built and packed with `npm run build && npm pack` producing `graph-nexus-1.0.0.tgz` [graph-nexus-installing-using-graph-nexus-with-react, graph-nexus-installing-using-graph-nexus-with-angular, graph-nexus-installing-using-graph-nexus-with-vue]
- Bundled icons must be copied to the public folder with `cp -R ./node_modules/graph-nexus/assets/icons ./public/icons` and configured with `GraphNexus.paths({ images: '/' })` [graph-nexus-installing-using-graph-nexus-with-react, graph-nexus-installing-using-graph-nexus-with-angular, graph-nexus-installing-using-graph-nexus-with-vue]
- React components (`Chart`, `TimeBar`) are imported from `graph-nexus/react` with `Chart` as default export, require React 17 or later as an optional peer dependency [graph-nexus-integrations-react-reference]
- Vue components (`GraphNexusChart`, `GraphNexusTimeBar`) are imported from `graph-nexus/vue` with `GraphNexusChart` as default export, require Vue 3 as an optional peer dependency [graph-nexus-integrations-vue-reference]
- Angular components (`GraphNexusChartComponent`, `GraphNexusTimeBarComponent`) are imported from `graph-nexus/angular`, are standalone components for Angular 15 and later, and are published as TypeScript source built by the app's Angular compiler [graph-nexus-installing-using-graph-nexus-with-angular, graph-nexus-integrations-angular-reference]
- All framework components render a `div` that fills its parent at 100% width and height, create the Nexus component on mount, and destroy it on unmount [graph-nexus-integrations-react-reference, graph-nexus-integrations-vue-reference, graph-nexus-integrations-angular-reference]
- The `data` prop/input accepts chart data objects, loads on creation, and reloads with `load()` when the object reference changes (React/Vue) or when changed (Angular) [graph-nexus-integrations-react-reference, graph-nexus-integrations-vue-reference, graph-nexus-integrations-angular-reference]
- The `options` prop/input is passed to `GraphNexus.create()` and re-applied with `options()` when the object reference changes (React/Vue) or when changed (Angular) [graph-nexus-integrations-react-reference, graph-nexus-integrations-vue-reference, graph-nexus-integrations-angular-reference]
- React handles events through the `on` prop mapping event names to handlers and `onReady` callback [graph-nexus-integrations-react-reference]
- Vue re-emits chart and time bar events under their own names including `@click`, `@double-click`, `@selection-change`, and `@ready` [graph-nexus-integrations-vue-reference]
- Nexus event handlers are attached with `chart.on()` and `timebar.on()`, detached with `chart.off()` and `timebar.off()`, and receive a single destructurable object [graph-nexus-basics-events-basics]
- The `off()` function without a handler detaches all handlers for the specified event, and without an event name detaches all handlers for all events [graph-nexus-basics-events-basics]
- The `bind()` events system was deprecated and is no longer supported, replaced by the `on()` events system [graph-nexus-basics-events-basics]
- The `click` event fires after pointer-up and selection occurs after the click event; `selection-change` should be used instead of calling `chart.selection()` inside a click handler [graph-nexus-basics-events-basics]
- Event handlers can call `preventDefault()` to prevent default behavior and use `setDragOptions` to customize drag behavior based on context like `modifierKeys.ctrl` [graph-nexus-basics-events-basics]
- The time bar supports histogram bars (time periods with cumulative counts), area plots (event distributions), selection lines (items within ranges), dynamic animation, navigation controls, local time and UTC time, multiple time bars with different granularity, and integration with charts in map mode [graph-nexus-basics-time-bar]
- Nexus Timeline integration uses `timeline.on('range', timelineRangeHandler)` with `timeline.getInRangeItems({ focus: false })` to retrieve visible entities, `chart.on('selection-change')` for chart selection changes, and `timeline.on('focus')` for timeline focus changes [graph-nexus-timeline-js-graph-nexus-integration, graph-nexus-timeline-react-graph-nexus-integration]
- Timeline focus API filters the timeline to show events on or connected to focused items via `timeline.focus(selectedNodeIds)` [graph-nexus-timeline-js-graph-nexus-integration, graph-nexus-timeline-react-graph-nexus-integration]
- Nodes are drawn as circles by default with diameter 56; `sh: 'box'` creates squares with default 56 points; `w` and `h` create rectangles; `e` scales circular and square nodes; `w` or `h` set to `'auto'` automatically sizes nodes to fit labels with optional `minWidth` or `minHeight`; `borderRadius` rounds corners [graph-nexus-features-node-and-combo-styling]
- Custom-shaped nodes use `w` for width and `h` for height with optional `borderRadius` for rounded corners [examples-advancednodestyles]
- The `t` label property (currently in beta) accepts an object for custom label styling or an array of objects for multiple individually styled labels [graph-nexus-features-node-and-combo-styling, examples-advancednodestyles]
- Labels can act as buttons, icons, or toggles; pointer events report the label under the pointer in `subItem`; labels with changing styles create progress bars or stacked bars [examples-advancednodestyles]
- Font icons use Unicode values in the node's `t` property or glyph's `fi` property; `GraphNexus.getFontIcon()` looks up Unicode values from class names; `IconFontFamily` option sets the font family unless overridden by item's `ff` property [graph-nexus-features-fonts-and-font-icons]
- Nexus uses `'sans-serif'` as default font family; `fontFamily` chart option sets the default; `ff` property sets font family for chart items [graph-nexus-features-fonts-and-font-icons]
- Custom fonts require CSS `@font-face` rules, browser access to font files, and loading with TypeKit WebFontLoader before creating the Nexus component; Font Awesome 5 multiple styles require unique font family declarations [graph-nexus-features-fonts-and-font-icons]
- Nexus supports TypeScript with minimum officially supported version 4.2; includes detailed type definitions updated with API changes; installing as a package makes definitions available automatically; import pattern is `import GraphNexus, { Chart, TimeBar } from 'graph-nexus';` [graph-nexus-installing-graph-nexus-and-typescript]

## Contradictions

- The Vue `data` prop default value is `null` and reloads with `load()` when it changes [graph-nexus-integrations-vue-reference], but the React `data` prop reloads with `load()` whenever its object reference changes [graph-nexus-integrations-react-reference] — the Vue implementation uses deep watching while React uses reference equality.
- Angular component host elements are inline by default and should have `display: block` [graph-nexus-integrations-angular-reference], but React and Vue components render `div` elements which are block-level by default [graph-nexus-integrations-react-reference, graph-nexus-integrations-vue-reference].

---

<!-- C4: graph-nexus-timeline-react-time-zones, graph-nexus-timeline-react-handling-time, graph-nexus-timeline-js-handling-time, graph-nexus-timeline-js-time-zones, graph-nexus-features-time-zones -->
# Time Handling and Time Zone Management in Graph Nexus Timeline

This cluster covers how the Graph Nexus Timeline SDK (both React and JavaScript variants) handles time values and time zones. The documentation explains JavaScript's Date object limitations, how Nexus Timeline represents time with varying precision levels, the relationship between UTC and local time zones, and best practices for handling time zone conversions when working with server-side data.

## Key facts

- JavaScript has no built-in functionality to manage multiple time zones but can map between UTC and the user's operating-system local time zone [graph-nexus-timeline-react-time-zones, graph-nexus-timeline-js-time-zones, graph-nexus-features-time-zones]
- The JavaScript Date constructor treats most input formats as local time, except single dateStrings with a declared time zone and millisecond numbers, which use UTC [graph-nexus-timeline-react-time-zones, graph-nexus-timeline-js-time-zones]
- JavaScript represents time as Date objects or millisecond numbers with millisecond resolution (one thousandth of a second) [graph-nexus-timeline-react-handling-time, graph-nexus-timeline-js-handling-time]
- Nexus Timeline always returns dates as Date objects [graph-nexus-timeline-react-handling-time, graph-nexus-timeline-js-handling-time]
- Nexus Timeline has no built-in functionality to manage time zones and displays dates exactly as they are passed in [graph-nexus-timeline-react-time-zones, graph-nexus-timeline-js-time-zones, graph-nexus-features-time-zones]
- Nexus Timeline supports nanoseconds by accepting and returning an extra timeNanoseconds property alongside standard date values [graph-nexus-timeline-react-handling-time, graph-nexus-timeline-js-handling-time]
- The timeNanoseconds value remains the same regardless of the time zone [graph-nexus-timeline-react-time-zones, graph-nexus-timeline-js-time-zones]
- Nexus Timeline selects milliseconds, microseconds, or nanoseconds resolution based on supplied values and applicable range limits [graph-nexus-timeline-react-handling-time]
- Millisecond resolution supports 00:00 1 January 1970 UTC ± 100,000,000 days, approximately 547,945 years [graph-nexus-timeline-react-handling-time, graph-nexus-timeline-js-handling-time]
- Microsecond resolution supports a chosen midpoint in the data ± 253 microseconds, approximately 570 years [graph-nexus-timeline-react-handling-time, graph-nexus-timeline-js-handling-time]
- Nanosecond resolution supports a chosen midpoint in the data ± 253 nanoseconds, approximately 208 days [graph-nexus-timeline-react-handling-time]
- Nexus Timeline interprets numbers as milliseconds since January 1, 1970, 00:00:00 UTC and displays them in UTC for users in all time zones [graph-nexus-timeline-react-time-zones, graph-nexus-timeline-js-time-zones, graph-nexus-features-time-zones]
- Moment.js is recommended for managing server-side time zone conversions [graph-nexus-timeline-react-time-zones, graph-nexus-features-time-zones]
- Most browsers do not allow time-zone rule changes, so JavaScript UTC conversion may be incorrect [graph-nexus-features-time-zones]
- For UTC dates on both server and browser, dates can be constructed directly from server times and passed to the time bar through an item's dt property [graph-nexus-features-time-zones]
- For UTC server dates and local user time, Nexus recommends converting dates to local time on the server before sending them and using the standard JavaScript constructor [graph-nexus-features-time-zones]

## Contradictions

None found.

---

<!-- C5: graph-nexus-features-graph-centrality, examples-centrality -->
# Graph Centrality Measures in Graph Nexus

The Graph Nexus JavaScript SDK provides five centrality algorithms for analyzing node importance in graph structures: degree, betweenness, closeness, eigencentrality, and PageRank. Each measure evaluates node significance differently, with configurable parameters for handling link direction and connectivity patterns. These algorithms are demonstrated through practical applications like transaction network analysis.

## Key facts

- Degree centrality scores nodes by the number of links they hold and includes links of any direction using `direction:'any'` [graph-nexus-features-graph-centrality]
- Degree counts the accounts each account sends money to or receives money from [examples-centrality]
- Betweenness centrality measures how often a node lies on shortest paths between other nodes and uses `directed:true` when link directions influence calculations [graph-nexus-features-graph-centrality]
- Betweenness counts the shortest paths that run through each account [examples-centrality]
- Closeness centrality assigns scores from the shortest-path distances between nodes and uses `direction:'any'` for directed graphs [graph-nexus-features-graph-centrality]
- Closeness centrality calculates the reciprocal of farness in fully connected graphs, where farness is the sum of distances to every other node [graph-nexus-features-graph-centrality]
- Closeness centrality sums the reciprocals of each possible path when graphs contain more than one connected component [graph-nexus-features-graph-centrality]
- Closeness measures how few transfers separate each account from every other account [examples-centrality]
- Eigencentrality evaluates a node's influence through the links of its connections and does not consider link direction [graph-nexus-features-graph-centrality]
- Eigencentrality is calculated separately for each disconnected component, and each component's values sum to that component's number of nodes [graph-nexus-features-graph-centrality]
- EigenCentrality rewards links to accounts that are themselves well connected [examples-centrality]
- PageRank assigns scores using connections and their connections while accounting for link direction and connection weight [graph-nexus-features-graph-centrality]
- PageRank weights incoming transfers by the score of the sender [examples-centrality]
- The Size by control offers Degree, Closeness, Betweenness, PageRank, and EigenCentrality [examples-centrality]
- Transaction network analysis uses a quarter of bank transfers between fictional bank customers, including people, employers, merchants, and suppliers [examples-centrality]

## Contradictions

None found.

---

<!-- C6: graph-nexus-features-chart-export, graph-nexus-features-pdf-export -->
# Chart and PDF Export Capabilities

The Graph Nexus JavaScript SDK provides chart export functionality currently in beta, supporting multiple output formats including PNG, JPEG, SVG, and PDF. The export API offers flexible sizing and extent options to control what portion of the chart is captured and how it scales. PDF export is built directly into Nexus without requiring additional dependencies, preserving vector graphics while embedding raster images, though with specific constraints around images and CORS requirements.

## Key facts

- The chart.export() function supports PNG, JPEG, SVG, and PDF formats [graph-nexus-features-chart-export]
- The extents option accepts 'view' or 'chart', with 'view' as the default for PDF export, determining whether to export the visible viewport or the entire chart [graph-nexus-features-chart-export] [graph-nexus-features-pdf-export]
- The fitTo option accepts width and height dimensions (scaling to one dimension or fitting within both maximums), 'page' for A4 portrait at 595 x 842 points, or no value for on-screen size [graph-nexus-features-chart-export] [graph-nexus-features-pdf-export]
- In map mode, extents and fitTo options are ignored, always exporting the on-screen view at its on-screen size [graph-nexus-features-chart-export]
- SVG export does not apply the adaptiveStyling option to preserve detail when zooming [graph-nexus-features-chart-export]
- PNG and JPEG adaptive styling depends on output size, with maximum export resolution depending on device, operating system, browser, and available memory [graph-nexus-features-chart-export]
- PDF export requires no additional dependency, import, or script tag because the PDF writer is built into Nexus [graph-nexus-features-pdf-export]
- chart.export({ type: 'pdf' }) returns url, blob (an application/pdf Blob), and warnings (containing { type, message } entries for inexact exports) [graph-nexus-features-pdf-export]
- PDF export preserves nodes, links, shapes, and labels as vector paths or text while embedding images as JPEG [graph-nexus-features-pdf-export]
- PDF export creates one page filled by the chart without margins, headings, or multi-page documents [graph-nexus-features-pdf-export]
- PDF images including SVG images and icons require CORS headers when served from another origin; otherwise they are omitted and an 'image' warning is added [graph-nexus-features-pdf-export]
- Map-mode chart export may exclude items from custom Leaflet layers, including markers and shadows [graph-nexus-features-chart-export]
- Multiple SVG images in an SVG export must not contain duplicate id values on elements such as mask or pattern [graph-nexus-features-chart-export]

## Contradictions

None found.