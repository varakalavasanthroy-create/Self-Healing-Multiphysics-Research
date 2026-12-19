function root = projectRoot()
%PROJECTROOT Absolute path of the project root, resolved from this file.
%   No absolute path is stored anywhere in the project: the root is always
%   derived from the location of this function, so the package runs unchanged
%   from any directory on any machine.
    root = fileparts(fileparts(mfilename("fullpath")));
end
