const fs = require('fs');
const archiver = require('archiver');
const path = require('path');

// Create a file to stream archive data to
const output = fs.createWriteStream('golden-feast-restaurant-system.zip');
const archive = archiver('zip', {
  zlib: { level: 9 } // Sets the compression level
});

// Listen for all archive data to be written
output.on('close', function() {
  console.log('ZIP file created successfully!');
  console.log('Total bytes: ' + archive.pointer());
  console.log('Archive has been finalized and the output file descriptor has closed.');
});

// Good practice to catch warnings (ie stat failures and other non-blocking errors)
archive.on('warning', function(err) {
  if (err.code === 'ENOENT') {
    console.warn('Warning:', err);
  } else {
    throw err;
  }
});

// Good practice to catch this error explicitly
archive.on('error', function(err) {
  throw err;
});

// Pipe archive data to the file
archive.pipe(output);

// Add files and directories
archive.file('app.py', { name: 'app.py' });
archive.file('package.json', { name: 'package.json' });

// Add templates directory
archive.directory('templates/', 'templates/');

// Add static directory
archive.directory('static/', 'static/');

// Add any other files that exist
const filesToCheck = ['README.md', 'requirements.txt', '.gitignore'];
filesToCheck.forEach(file => {
  if (fs.existsSync(file)) {
    archive.file(file, { name: file });
  }
});

// Finalize the archive (ie we are done appending files but streams have to finish yet)
archive.finalize();