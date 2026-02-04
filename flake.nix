{
  description = "";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-25.11";
  };

  # Add nix-community cache for unfree cuda packages
  # Requires user to be trusted user e.g. NixOs nix.settings.trusted-users
  nixConfig = {
    extra-substituters = [
      "https://cache.nixos-cuda.org"
    ];
    extra-trusted-public-keys = [
      "cache.nixos-cuda.org:74DUi4Ye579gUqzH4ziL9IyiJBlDpMRn9MBN8oNan9M="
    ];
  };

  outputs = {
    self,
    nixpkgs,
  }: let
    system = "x86_64-linux";
    pkgs = import nixpkgs {
      inherit system;
      config = {
        allowUnfree = true;
        cudaSupport = true; # crucial to use packages from cuda-cache
      };
    };
  in {
    devShells.${system}.default = pkgs.mkShell {
      packages = [
        pkgs.uv
        pkgs.python312

        pkgs.ollama-cuda

        pkgs.postgresql
        pkgs.postgresql.pg_config

        #pkgs.docker

        pkgs.cudaPackages.cuda_nvcc
        pkgs.cudaPackages.cudatoolkit
        pkgs.cudaPackages.cudnn
      ];

      shellHook = ''
        export LD_LIBRARY_PATH=/run/opengl-driver/lib:${pkgs.lib.makeLibraryPath [
          pkgs.stdenv.cc.cc
          pkgs.cudaPackages.cudatoolkit
          pkgs.openssl
          pkgs.zlib
          pkgs.curl
        ]}

        export CUDA_PATH=${pkgs.cudaPackages.cudatoolkit}

        export UV_PYTHON=${pkgs.python312}
        export UV_PYTHON_DOWNLOADS="never"

        export PGDATA="$PWD/.db"
        export PGHOST="$PGDATA"
        export PGLOG="$PGDATA/log"

        if [ ! -f "pyproject.toml" ]; then
          echo "Initializing uv project..."
          uv init
        fi

        if [ ! -d ".venv" ]; then
          echo "Creating Python virtual environment with uv..."
          uv venv
        fi

        echo "Activate virtual environment"
        source .venv/bin/activate
      '';
    };
  };
}
