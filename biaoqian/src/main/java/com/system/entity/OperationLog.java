package com.system.entity;

import lombok.Data;
import java.util.Date;

@Data
public class OperationLog {
    private Long id;
    private Long adminId;
    private String operation;
    private String module;
    private String content;
    private String ip;
    private Date createTime;
}

