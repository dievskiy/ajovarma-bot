const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
const envPath = path.resolve(args[0] || './.env');
const outPath = path.resolve(args[1] || './sam-env.json');

function parseEnv(content) {
  return content.split('\n').reduce((acc, line) => {
    const match = line.match(/^([A-Za-z_][A-Za-z0-9_]*)=(.*)$/);
    if (match) {
      let value = match[2].trim();
      // Strip surrounding quotes if present
      if (
        (value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'"))
      ) {
        value = value.slice(1, -1);
      }
      acc[match[1]] = value;
    }
    return acc;
  }, {});
}

const envRaw = fs.readFileSync(envPath, 'utf-8');
const envVars = parseEnv(envRaw);

const samEnv = {
  Parameters: envVars,
};

fs.writeFileSync(outPath, JSON.stringify(samEnv, null, 2));
console.log('Wrote SAM env JSON to', outPath);
