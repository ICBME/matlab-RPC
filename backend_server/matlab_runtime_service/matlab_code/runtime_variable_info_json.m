function json_output = runtime_variable_info_json(max_preview_len)
    if nargin < 1
        max_preview_len = 200;
    end

    info = evalin('base', 'whos');
    [~, sorted_indices] = sort(upper({info.name}));
    info = info(sorted_indices);

    variables = struct('name', {}, 'class_name', {}, 'size', {}, 'preview', {});

    for idx = 1:length(info)
        entry = info(idx);
        size_str = strjoin(string(entry.size), 'x');
        preview = local_preview(entry.name, max_preview_len);

        variables(end + 1) = struct( ...
            'name', entry.name, ...
            'class_name', entry.class, ...
            'size', size_str, ...
            'preview', preview ...
        );
    end

    json_output = jsonencode(variables);
end

function preview = local_preview(variable_name, max_preview_len)
    try
        value = evalin('base', variable_name);
        text = strtrim(evalc('disp(value)'));
        text = regexprep(text, '\s+', ' ');
    catch err
        text = sprintf('[Preview unavailable: %s]', err.message);
    end

    if strlength(text) > max_preview_len
        preview = char(extractBefore(string(text), max_preview_len) + "...");
    else
        preview = char(text);
    end
end
