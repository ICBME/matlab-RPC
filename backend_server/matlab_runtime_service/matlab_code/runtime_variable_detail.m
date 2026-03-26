function output = runtime_variable_detail(variable_name, max_output_len)
    if nargin < 2
        max_output_len = 800;
    end

    try
        cmd = sprintf('disp(%s)', variable_name);
        output = evalc(['evalin(''base'', ''' strrep(cmd, '''', '''''') ''');']);
    catch err
        output = sprintf('Failed to inspect %s: %s', variable_name, err.message);
    end

    if strlength(output) > max_output_len
        output = char(extractBefore(string(output), max_output_len) + "...");
    end
end
