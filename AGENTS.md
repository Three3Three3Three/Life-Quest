# Agent Guide

## Project overview

Life-Quest is a browser-only task management app implemented in plain HTML, CSS, and JavaScript modules.

## Development guidelines

- Keep the app dependency-free.
- Preserve accessible labels and keyboard navigation.
- Use ES modules for JavaScript behavior.
- Store persistent application state through `js/storage.js`.
- Keep player progression logic in `js/player.js`.
- Keep task creation and task behavior in `js/tasks.js` and `js/app.js`.
- Test changes in a browser served through HTTP rather than by opening `index.html` with `file://`.
