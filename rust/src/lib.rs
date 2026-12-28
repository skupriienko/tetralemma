#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':' in object".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(map)
}

fn round_scale(x: f64, scale: f64) -> f64 {
    if !x.is_finite() || x == 0.0 {
        return 0.0;
    }
    let sign = if x < 0.0 { -1.0 } else { 1.0 };
    let val = (x.abs() * scale + 0.5).floor() / scale;
    let out = sign * val;
    if out == 0.0 { 0.0 } else { out }
}

pub fn solve_catuskoti_tetralemma(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let option_a = payload
        .get("option_a")
        .and_then(|v| v.as_str())
        .unwrap_or("Option A")
        .trim()
        .to_string();
    let option_b = payload
        .get("option_b")
        .and_then(|v| v.as_str())
        .unwrap_or("Option B")
        .trim()
        .to_string();
    let problem = payload
        .get("problem")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim()
        .to_string();

    let mut total_w = 0.0_f64;
    let mut raw_a = 0.0_f64;
    let mut raw_b = 0.0_f64;
    let mut raw_both = 0.0_f64;
    let mut raw_neither = 0.0_f64;
    let mut both_blocked = 0_i64;

    if let Some(arr) = payload.get("constraints").and_then(|v| v.as_array()) {
        for item in arr {
            if let Some(obj) = item.as_object() {
                let w = obj
                    .get("weight")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(1.0)
                    .max(0.0);
                let sat_a = obj
                    .get("satisfies_a")
                    .and_then(|v| v.as_bool())
                    .unwrap_or(false);
                let sat_b = obj
                    .get("satisfies_b")
                    .and_then(|v| v.as_bool())
                    .unwrap_or(false);
                let sep = obj
                    .get("separable")
                    .and_then(|v| v.as_bool())
                    .unwrap_or(false);
                let inv = obj
                    .get("invertible")
                    .and_then(|v| v.as_bool())
                    .unwrap_or(false);

                total_w += w;
                if sat_a {
                    raw_a += w;
                }
                if sat_b {
                    raw_b += w;
                }
                if sat_a || sat_b || sep {
                    raw_both += w;
                }
                if inv || (!sat_a && !sat_b) {
                    raw_neither += w;
                }
                if !sat_a && !sat_b {
                    both_blocked += 1;
                }
            }
        }
    }

    let denom = if total_w > 0.0 { total_w } else { 1.0 };
    let mut score_both = raw_both / denom;
    if raw_a < denom && raw_b < denom && total_w > 0.0 {
        score_both -= 0.05;
    }
    let mut score_neither = raw_neither / denom;
    if both_blocked > 0 && total_w > 0.0 {
        score_neither += 0.1;
    }

    let s_a = round_scale((raw_a / denom).clamp(0.0, 1.0), 10000.0);
    let s_b = round_scale((raw_b / denom).clamp(0.0, 1.0), 10000.0);
    let s_both = round_scale(score_both.clamp(0.0, 1.0), 10000.0);
    let s_neither = round_scale(score_neither.clamp(0.0, 1.0), 10000.0);

    let mut corners = vec![
        (
            s_a,
            "A",
            format!("Commit purely to {option_a}"),
            "Satisfies Option A constraints directly",
        ),
        (
            s_b,
            "B",
            format!("Commit purely to {option_b}"),
            "Satisfies Option B constraints directly",
        ),
        (
            s_both,
            "Both",
            format!("Structured temporal/spatial separation of {option_a} and {option_b}"),
            "Combines both options across separated scopes or phases",
        ),
        (
            s_neither,
            "Neither",
            "Invert shared false premise and reframe problem space".to_string(),
            "Dissolves binary deadlock via premise inversion",
        ),
    ];

    corners.sort_by(|x, y| {
        y.0.partial_cmp(&x.0)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| x.1.cmp(y.1))
    });

    let recommended = corners[0].1.to_string();
    let corners_json: Vec<JsonValue> = corners
        .into_iter()
        .map(|(sc, cname, strat, rat)| {
            let mut m = BTreeMap::new();
            m.insert("corner".to_string(), JsonValue::Str(cname.to_string()));
            m.insert("strategy".to_string(), JsonValue::Str(strat));
            m.insert("score".to_string(), JsonValue::Float(sc));
            m.insert("rationale".to_string(), JsonValue::Str(rat.to_string()));
            JsonValue::Object(m)
        })
        .collect();

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(true));
    out.insert("problem".to_string(), JsonValue::Str(problem));
    out.insert("option_a".to_string(), JsonValue::Str(option_a));
    out.insert("option_b".to_string(), JsonValue::Str(option_b));
    out.insert(
        "total_weight".to_string(),
        JsonValue::Float(round_scale(total_w, 10000.0)),
    );
    out.insert(
        "recommended_corner".to_string(),
        JsonValue::Str(recommended),
    );
    out.insert("corners".to_string(), JsonValue::Array(corners_json));
    JsonValue::Object(out)
}

pub fn update_bayesian_belief(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let prior = payload
        .get("prior")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.5)
        .clamp(1e-6, 1.0 - 1e-6);

    let mut log_odds = (prior / (1.0 - prior)).ln();
    let mut steps: Vec<JsonValue> = Vec::new();

    if let Some(arr) = payload.get("likelihoods").and_then(|v| v.as_array()) {
        for item in arr {
            if let Some(obj) = item.as_object() {
                let ev = obj
                    .get("evidence")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let pe_h = obj
                    .get("p_e_given_h")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(0.5)
                    .clamp(1e-6, 1.0 - 1e-6);
                let pe_nh = obj
                    .get("p_e_given_not_h")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(0.5)
                    .clamp(1e-6, 1.0 - 1e-6);
                let lr = pe_h / pe_nh;
                log_odds += lr.ln();
                let post_step = 1.0 / (1.0 + (-log_odds).exp());

                let mut m = BTreeMap::new();
                m.insert("evidence".to_string(), JsonValue::Str(ev));
                m.insert(
                    "likelihood_ratio".to_string(),
                    JsonValue::Float(round_scale(lr, 10000.0)),
                );
                m.insert(
                    "posterior".to_string(),
                    JsonValue::Float(round_scale(post_step, 10000.0)),
                );
                steps.push(JsonValue::Object(m));
            }
        }
    }

    let posterior = 1.0 / (1.0 + (-log_odds).exp());
    let brier_score = match payload.get("outcome") {
        Some(JsonValue::Bool(b)) => {
            let y = if *b { 1.0 } else { 0.0 };
            Some(round_scale((posterior - y).powi(2), 10000.0))
        }
        Some(v) => v.as_f64().map(|y| {
            let yc = y.clamp(0.0, 1.0);
            round_scale((posterior - yc).powi(2), 10000.0)
        }),
        None => None,
    };

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(true));
    out.insert("prior".to_string(), JsonValue::Float(round_scale(prior, 10000.0)));
    out.insert(
        "posterior".to_string(),
        JsonValue::Float(round_scale(posterior, 10000.0)),
    );
    out.insert(
        "log_odds".to_string(),
        JsonValue::Float(round_scale(log_odds, 10000.0)),
    );
    out.insert(
        "brier_score".to_string(),
        brier_score.map(JsonValue::Float).unwrap_or(JsonValue::Null),
    );
    out.insert("steps".to_string(), JsonValue::Array(steps));
    JsonValue::Object(out)
}

pub fn lint_sunkcost_purchase(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let sunk_spend = payload
        .get("sunk_spend")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0)
        .max(0.0);
    let future_cost = payload
        .get("future_cost")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0)
        .max(0.0);
    let expected_future_value = payload
        .get("expected_future_value")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0)
        .max(0.0);
    let opportunity_cost = payload
        .get("opportunity_cost")
        .and_then(|v| v.as_f64())
        .unwrap_or(0.0)
        .max(0.0);
    let cooling_off_threshold = payload
        .get("cooling_off_threshold")
        .and_then(|v| v.as_f64())
        .unwrap_or(500.0)
        .max(0.0);

    let forward_net = round_scale(expected_future_value - future_cost - opportunity_cost, 10000.0);
    let sunk_fallacy_risk = sunk_spend > 0.0 && forward_net <= 0.0;
    let cooling_off_required = future_cost >= cooling_off_threshold;
    let proceed = forward_net > 0.0 && !cooling_off_required;
    let verdict = if forward_net <= 0.0 {
        "abort_sunk_cost"
    } else if cooling_off_required {
        "cool_off_review"
    } else {
        "proceed_forward_ev"
    };

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(forward_net > 0.0));
    out.insert(
        "sunk_spend_ignored".to_string(),
        JsonValue::Float(round_scale(sunk_spend, 10000.0)),
    );
    out.insert(
        "future_cost".to_string(),
        JsonValue::Float(round_scale(future_cost, 10000.0)),
    );
    out.insert(
        "expected_future_value".to_string(),
        JsonValue::Float(round_scale(expected_future_value, 10000.0)),
    );
    out.insert(
        "opportunity_cost".to_string(),
        JsonValue::Float(round_scale(opportunity_cost, 10000.0)),
    );
    out.insert("forward_net_value".to_string(), JsonValue::Float(forward_net));
    out.insert(
        "sunk_cost_fallacy_risk".to_string(),
        JsonValue::Bool(sunk_fallacy_risk),
    );
    out.insert(
        "cooling_off_required".to_string(),
        JsonValue::Bool(cooling_off_required),
    );
    out.insert("proceed".to_string(), JsonValue::Bool(proceed));
    out.insert("verdict".to_string(), JsonValue::Str(verdict.to_string()));
    JsonValue::Object(out)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing 'op' field");
    };
    let empty = BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut m = BTreeMap::new();
            m.insert("pong".to_string(), JsonValue::Bool(true));
            m.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            m.insert(
                "version".to_string(),
                JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()),
            );
            ok_response(JsonValue::Object(m))
        }
        "solve_catuskoti_tetralemma" => ok_response(solve_catuskoti_tetralemma(payload)),
        "update_bayesian_belief" => ok_response(update_bayesian_belief(payload)),
        "lint_sunkcost_purchase" => ok_response(lint_sunkcost_purchase(payload)),
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_tetralemma_bayes_sunkcost() {
        let raw_t = r#"{"op":"solve_catuskoti_tetralemma","payload":{"option_a":"Monolith","option_b":"Microservices","constraints":[{"id":"c1","weight":1.0,"satisfies_a":false,"satisfies_b":false,"separable":true,"invertible":true}]}}"#;
        let req_t = json::parse_json(raw_t).expect("valid json");
        let resp_t = dispatch_request(&req_t);
        let res_t = resp_t.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res_t.get("recommended_corner").unwrap().as_str(), Some("Neither"));

        let raw_b = r#"{"op":"update_bayesian_belief","payload":{"prior":0.5,"likelihoods":[{"evidence":"test","p_e_given_h":0.8,"p_e_given_not_h":0.2}],"outcome":1}}"#;
        let req_b = json::parse_json(raw_b).expect("valid json");
        let resp_b = dispatch_request(&req_b);
        let res_b = resp_b.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res_b.get("posterior").unwrap().as_f64(), Some(0.8));
        assert_eq!(res_b.get("brier_score").unwrap().as_f64(), Some(0.04));

        let raw_s = r#"{"op":"lint_sunkcost_purchase","payload":{"sunk_spend":10000.0,"future_cost":600.0,"expected_future_value":400.0}}"#;
        let req_s = json::parse_json(raw_s).expect("valid json");
        let resp_s = dispatch_request(&req_s);
        let res_s = resp_s.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res_s.get("sunk_cost_fallacy_risk").unwrap().as_bool(), Some(true));
        assert_eq!(res_s.get("verdict").unwrap().as_str(), Some("abort_sunk_cost"));
    }
}
